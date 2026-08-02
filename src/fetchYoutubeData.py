# fetchYoutubeData.py — pulls comments + replies for the curated Tesla vs BYD video list

import json
import time
from youtubeClient import youtubeClient
from videoList import VIDEOS


def fetchCommentsForVideo(client, videoId, maxComments=500):
    """Pull up to maxComments top-level comments + their replies for one video."""
    comments = []
    next_page_token = None

    while len(comments) < maxComments:
        try:
            response = client.commentThreads().list(
                videoId=videoId,
                part='snippet,replies',
                maxResults=100,
                pageToken=next_page_token,
                textFormat='plainText',
                order='relevance'
            ).execute()
        except Exception as e:
            print(f"  Error fetching comments for {videoId}: {e}")
            break

        for thread in response.get('items', []):
            top = thread['snippet']['topLevelComment']['snippet']
            top_comment_id = thread['snippet']['topLevelComment']['id']

            comments.append({
                'commentId': top_comment_id,
                'parentId': None,
                'author': top['authorDisplayName'],
                'authorChannelId': top.get('authorChannelId', {}).get('value'),
                'text': top['textDisplay'],
                'publishedAt': top['publishedAt'],
                'likeCount': top.get('likeCount', 0),
            })

            if 'replies' in thread:
                for reply in thread['replies']['comments']:
                    r = reply['snippet']
                    comments.append({
                        'commentId': reply['id'],
                        'parentId': top_comment_id,
                        'author': r['authorDisplayName'],
                        'authorChannelId': r.get('authorChannelId', {}).get('value'),
                        'text': r['textDisplay'],
                        'publishedAt': r['publishedAt'],
                        'likeCount': r.get('likeCount', 0),
                    })

        next_page_token = response.get('nextPageToken')
        if not next_page_token:
            break

    return comments[:maxComments]


def fetchVideoMetadata(client, videoIds):
    """Batch fetch metadata for many videos at once (1 quota unit per batch of 50)."""
    metadata = {}
    for i in range(0, len(videoIds), 50):
        batch = videoIds[i:i+50]
        response = client.videos().list(
            id=','.join(batch),
            part='snippet,statistics'
        ).execute()
        for item in response.get('items', []):
            metadata[item['id']] = {
                'title': item['snippet']['title'],
                'channelTitle': item['snippet']['channelTitle'],
                'channelId': item['snippet']['channelId'],
                'publishedAt': item['snippet']['publishedAt'],
                'viewCount': int(item['statistics'].get('viewCount', 0)),
                'likeCount': int(item['statistics'].get('likeCount', 0)),
                'commentCount': int(item['statistics'].get('commentCount', 0)),
            }
    return metadata


def main():
    client = youtubeClient()

    videoIds = [v['videoId'] for v in VIDEOS]
    print(f"Fetching metadata for {len(videoIds)} videos...")
    metadata = fetchVideoMetadata(client, videoIds)

    output = {'videos': []}

    for v in VIDEOS:
        vid = v['videoId']
        meta = metadata.get(vid, {})
        title = meta.get('title', vid)
        print(f"\n→ [{v['category']}] {title[:70]}")

        comments = fetchCommentsForVideo(client, vid, maxComments=1000)
        print(f"  collected {len(comments)} comments")

        output['videos'].append({
            'videoId': vid,
            'category': v['category'],
            'channel': v['channel'],
            'title': meta.get('title'),
            'channelTitle': meta.get('channelTitle'),
            'publishedAt': meta.get('publishedAt'),
            'viewCount': meta.get('viewCount'),
            'likeCount': meta.get('likeCount'),
            'commentCount': meta.get('commentCount'),
            'comments': comments,
        })

        time.sleep(0.5)

    with open('teslaBYDDataDump.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    total = sum(len(v['comments']) for v in output['videos'])
    print(f"\nDone. {total} total comments saved to teslaBYDDataDump.json")


if __name__ == '__main__':
    main()