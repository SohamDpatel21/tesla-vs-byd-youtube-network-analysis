# Tesla vs BYD on YouTube: Community Structure, Influence & Bridge Users

Two companies dominate the electric vehicle conversation right now, and they represent opposite bets. Tesla leans on software and self driving, BYD on price and scale. I wanted to see what that rivalry actually looks like when real people argue about it, so I collected the comment threads under Australian EV videos on YouTube and treated them as a social network: who talks to whom, which groups form, who holds the discussion together, and how the mood differs between the two camps.

The result is a directed reply network of roughly 1,150 active users, analysed with community detection, centrality measures, and NLP (sentiment and topic modelling) layered on top of the structure.

## The questions

Three questions, each answered with a different part of the analysis:

1. **How is the discussion community structured?** Is it just Tesla people versus BYD people, or something more layered?
2. **Who are the most influential users?** And is influence about posting the most, or sitting in the right place in the network?
3. **Which users bridge the two sides?** Who actually carries conversation across an otherwise divided space?

## Data

I collected the data myself through the YouTube Data API v3, targeting Australian EV videos with search terms like "Tesla Australia," "BYD Australia," and "Tesla vs BYD."

The dataset covers 17,834 comments across 37 videos, from 9,718 unique users, collected between 6 and 13 May 2026. From those comments I extracted 11,537 reply relationships, which become the edges of the network. The fields used were comment and author IDs (the network nodes), parent comment IDs (the edges), comment text (for NLP), timestamps (for time analysis), and like counts (for engagement).

A note on privacy: the raw dataset contains real YouTube usernames and channel IDs, so it is not committed to this repo. Usernames in the report tables are anonymised as User_01, User_02, and so on. The collection scripts are included so the method is fully transparent, and you just add your own API key to run them.

## Approach

**Network.** I built a directed, weighted graph in NetworkX. Each node is a user and each edge is a reply, weighted by how often two users interacted. Low activity accounts and one off commenters were filtered out so the analysis focuses on people actually part of the conversation.

**Communities.** I used Louvain, chosen because it scales well to thousands of nodes and optimises modularity, which makes it good for finding the clusters that form naturally through repeated interaction.

**Influence.** I used four centrality measures rather than one, because they capture different things: degree (raw activity), eigenvector (connected to other influential people), betweenness (sits between groups), and PageRank (attention from already influential users). Applying PageRank to a directed reply network goes a little beyond the standard toolkit and gave the most interesting read on influence.

**NLP.** I ran both VADER and BERT for sentiment. VADER because it is built for informal social text, and BERT to add a context aware transformer view and compare the two. For themes I used LDA topic modelling, then mapped the topics back onto the communities.

## What I found

**The network is clustered, not binary.** After filtering, the core network had 1,159 users and 11,537 edges, with a modularity of 0.42 across 10 communities. That is a clear sign the conversation splits into distinct groups rather than one blob or a simple two way split. Some communities were strongly Tesla or BYD oriented, while others were comparison focused, arguing pricing, charging, and value across both brands.

![Community structure of the YouTube reply network](outputs/01-community-network.png)

**Influence is about position, not volume.** A handful of users ranked high across PageRank and eigenvector centrality, and tellingly, some very high volume commenters did not. Posting a lot is not the same as mattering. The users who shaped discussion were the ones sitting in structurally central spots, connected to the right people.

**Bridge users hold the space together.** Using betweenness centrality, I identified the users connecting otherwise separate communities. They fell into three types: balanced comparers who weigh both brands, contrarians who challenge whatever the local consensus is, and information aggregators sharing news across groups. Without them, the Tesla and BYD sides would be far more isolated.

![Top bridge users by betweenness centrality](outputs/02-bridge-users.png)

**Tesla threads run hotter, BYD threads run practical.** Sentiment analysis showed Tesla discussion with stronger polarity, meaning more strongly positive and more strongly negative, driven by topics like autonomous driving, Elon Musk, and brand loyalty. BYD discussion skewed more neutral and information driven, centred on price, value, and battery.

![BERT sentiment comparison: Tesla vs BYD](outputs/03-bert-sentiment.png)

**Topic and structure line up.** Mapping LDA topics onto communities tied it together. Tesla oriented groups clustered on innovation and self driving, BYD oriented groups on affordability and practicality, and bridge heavy groups on direct comparison. Technology topics drew more positive sentiment, while reliability and manufacturing topics drew more negative.

![Topic distribution across communities](outputs/04-topic-communities.png)

## What's in the repo

```
tesla-vs-byd-youtube-network-analysis/
├── README.md
├── requirements.txt
├── tesla-byd-youtube-analysis-report.pdf   # full write-up
├── notebooks/
│   └── tesla_byd_analysis.ipynb            # end-to-end analysis
├── src/                                     # data collection (YouTube API)
│   ├── config.py                            # add your own API key here
│   ├── fetchYoutubeData.py
│   ├── videoList.py
│   ├── youtubeClient.py
│   ├── YouTubeProcessing.py
│   └── youtubeTextProcessing.py
└── outputs/                                 # key figures
```

The raw JSON dataset is not included because it holds real user data. To reproduce collection, add your own YouTube Data API key inside `src/config.py`.

## Running it

```bash
git clone https://github.com/SohamDpatel21/tesla-vs-byd-youtube-network-analysis.git
cd tesla-vs-byd-youtube-network-analysis
pip install -r requirements.txt

# to re-collect data (needs your own API key):
# open src/config.py and paste your key, then:
python src/fetchYoutubeData.py

# to run the analysis:
jupyter notebook notebooks/tesla_byd_analysis.ipynb
```

All required libraries are listed in `requirements.txt` (pandas, networkx, python-louvain, nltk, scikit-learn, vaderSentiment, transformers, matplotlib, seaborn, plotly, and more).

## Limitations

Being upfront about the edges of this:

The analysis is English only, so multilingual Australian commenters are under represented. The Australian focus is approximate, based on video selection rather than verified user location. The network is built from reply relationships only, so likes and passive viewing are not captured, meaning this is one slice of engagement rather than all of it. The sentiment models also miss sarcasm; VADER and BERT disagreed most on sarcastic and highly contextual comments, which is exactly where automated sentiment struggles. Finally, this is a snapshot from one week in May 2026, and EV discussion shifts with every product launch and news cycle.

## Why I built it

I'm moving toward analytics and data roles, and I wanted a project that shows I can take a vague, real question, "what does this rivalry actually look like online," and carry it all the way from collecting messy API data to a structured network, layered NLP, and findings a non technical reader can follow. Combining network structure with text analysis is the part I find most interesting: the structure tells you who matters, and the text tells you why.

---

*This was originally a postgraduate team project (RMIT COSC2671). I led the project and built the data collection, network analysis, and NLP pipeline. Published with my teammates' permission.*
