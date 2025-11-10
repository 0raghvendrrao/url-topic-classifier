# Design Document: URL Topic Classifier

## Overview

This system extracts topics from web pages by removing noise and analyzing content.

## Problem

Web pages have lots of clutter:
- Navigation menus
- Advertisements
- Footer/header content
- Social media widgets
- Scripts and styles

We need to filter this out and find the real topics.

## Solution

### How It Works

1. **Fetch URL**: Get HTML from the web page
2. **Parse HTML**: Convert to a structure we can work with
3. **Remove Noise**: Delete scripts, ads, navigation
4. **Extract Content**: Get the main text
5. **Find Topics**: Look for important phrases and words
6. **Score Topics**: Rank them by importance

### Main Components

- **HTTPClient**: Fetches web pages
- **ContentExtractor**: Removes noise and gets main content
- **MetadataExtractor**: Gets title, headings, meta tags
- **TextCleaner**: Cleans up text
- **TopicIdentifier**: Finds and scores topics

### Topic Scoring

**Phrases (multi-word)**:
- Score = frequency × position × length
- Position: 5 if in first 20%, 3 if in first 50%, 1 otherwise
- Length: shorter phrases score higher (5 - word_count)

**Single Words**:
- Score = frequency × position × metadata_boost × url_boost
- Metadata boost: 3.0 if in title/headings, else 1.0
- URL boost: 5.0 if in URL, else 1.0

## AI/Automation Design

### Goal

Use AI and automation to improve:
1. **Topic Quality**: Better, more relevant topics
2. **Reliability**: Fewer errors, more consistent results
3. **Performance**: Faster processing
4. **Scale**: Handle more URLs

### 1. Improving Topic Quality

#### Machine Learning for Relevance

**Problem**: Current scoring is rule-based and may miss important topics.

**Solution**: Train a model to learn what makes a good topic.

**How**:
- Collect examples of good and bad topics
- Train a model (like BERT) to score topic relevance
- Use the model to filter and rank topics

**Benefits**:
- Learns from real examples
- Better understanding of context
- Adapts to different types of pages

#### Named Entity Recognition (NER)

**Problem**: Missing important named things like products, people, companies.

**Solution**: Use NLP to find entities automatically.

**How**:
- Use tools like spaCy to find:
  - Products (e.g., "Cuisinart Toaster")
  - People (e.g., "Edward Snowden")
  - Companies (e.g., "Amazon", "CNN")
  - Locations, dates, etc.

**Benefits**:
- Finds structured information
- Better categorization
- More accurate for specific names

#### Topic Modeling

**Problem**: May miss related topics or themes.

**Solution**: Use topic modeling to discover hidden themes.

**How**:
- Use BERTopic or LDA to find topic clusters
- Group related content together
- Identify main themes automatically

**Benefits**:
- Discovers topics we might miss
- Groups related content
- Shows topic relationships

### 2. Improving Reliability

#### Retry Logic with Backoff

**Problem**: Network errors cause failures.

**Solution**: Automatically retry with delays.

**How**:
- If request fails, wait 1 second and try again
- Try up to 3 times
- Use exponential backoff (wait longer each time)

**Benefits**:
- Handles temporary network issues
- More successful requests
- Better user experience

#### Error Monitoring

**Problem**: Don't know when things break.

**Solution**: Track errors and alert when problems occur.

**How**:
- Log all errors
- Track error rates
- Alert when errors spike
- Monitor success rates

**Benefits**:
- Find problems quickly
- Fix issues before users notice
- Better system health

#### Fallback Strategies

**Problem**: If one method fails, everything fails.

**Solution**: Have backup methods.

**How**:
- If main content extraction fails, try simpler method
- If topic extraction fails, use word frequency
- Always return something, even if not perfect

**Benefits**:
- System keeps working
- Graceful degradation
- Better uptime

### 3. Improving Performance

#### Caching

**Problem**: Processing the same URL multiple times is slow.

**Solution**: Cache results.

**How**:
- Store parsed content and topics in Redis
- Check cache before processing
- Cache for 24 hours (or configurable)

**Benefits**:
- Much faster for repeated URLs
- Less server load
- Better response times

#### Parallel Processing

**Problem**: Processing one URL at a time is slow.

**Solution**: Process multiple URLs at once.

**How**:
- Use async/threading to process multiple URLs
- Process in batches
- Use worker pools

**Benefits**:
- Handle more URLs per second
- Better resource usage
- Faster batch processing

#### Content Optimization

**Problem**: Processing large pages is slow.

**Solution**: Optimize content processing.

**How**:
- Process content in chunks
- Skip very large pages (configurable limit)
- Use efficient parsing

**Benefits**:
- Faster processing
- Lower memory usage
- Better performance

### 4. Improving Scale

#### Distributed Architecture

**Problem**: Single server can't handle many requests.

**Solution**: Use multiple servers.

**How**:
- Load balancer distributes requests
- Multiple worker servers process URLs
- Shared cache (Redis) for results
- Queue system (Celery) for batch jobs

**Benefits**:
- Handle thousands of URLs per second
- Can add more servers as needed
- Better fault tolerance

#### Batch Processing

**Problem**: Processing URLs one by one is slow.

**Solution**: Process URLs in batches.

**How**:
- Queue URLs for processing
- Workers process batches
- Results stored in database

**Benefits**:
- Process many URLs efficiently
- Better resource usage
- Can handle large jobs

#### Auto-scaling

**Problem**: Need more servers during peak times.

**Solution**: Automatically add/remove servers.

**How**:
- Monitor request queue length
- Add workers when queue is long
- Remove workers when idle

**Benefits**:
- Handles traffic spikes
- Cost efficient (only pay for what you use)
- Always enough capacity

### Implementation Plan

**Phase 1 (Weeks 1-2)**: Foundation
- Add caching (Redis)
- Implement retry logic
- Set up error monitoring
- Add basic metrics

**Phase 2 (Months 1-2)**: AI Integration
- Collect training data
- Train relevance model
- Add NER (spaCy)
- Test ML vs rule-based

**Phase 3 (Months 3-4)**: Scale
- Deploy distributed architecture
- Add batch processing
- Implement auto-scaling
- Optimize performance

**Phase 4 (Months 5-6)**: Advanced
- Topic modeling
- Feedback collection
- Continuous learning
- Domain-specific models

### Success Metrics

**Quality**:
- >80% of topics marked as relevant by humans
- Better coverage of important topics

**Reliability**:
- >99.9% uptime
- <1% error rate
- Fast error recovery

**Performance**:
- <2 seconds response time (cached)
- <5 seconds response time (new)
- >100 URLs/second per worker

**Scale**:
- Handle 1M+ URLs per day
- Auto-scale to handle spikes
- Efficient resource usage
