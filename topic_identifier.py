import re
from collections import Counter

from logger_utils import setup_logger
from text_cleaner import TextCleaner


class TopicIdentifier:
    # Stop words list from: https://www.semrush.com/blog/seo-stop-words/
    STOP_WORDS = {
        "a", "about", "above", "actually", "after", "again", "against", "all", "almost", "also", "although", "always", "am", "an", "and", "any", "are", "as", "at",
        "be", "became", "become", "because", "been", "before", "being", "below", "between", "both", "but", "by",
        "can", "could",
        "did", "do", "does", "doing", "down", "during",
        "each", "either", "else",
        "few", "for", "from", "further",
        "had", "has", "have", "having", "he", "he'd", "he'll", "hence", "he's", "her", "here", "here's", "hers", "herself", "him", "himself", "his", "how", "how's",
        "i", "i'd", "i'll", "i'm", "i've", "if", "in", "into", "is", "it", "it's", "its", "itself",
        "just",
        "let's",
        "may", "maybe", "me", "might", "mine", "more", "most", "must", "my", "myself",
        "neither", "nor", "not",
        "of", "oh", "on", "once", "only", "ok", "or", "other", "ought", "our", "ours", "ourselves", "out", "over", "own",
        "same", "she", "she'd", "she'll", "she's", "should", "so", "some", "such",
        "than", "that", "that's", "the", "their", "theirs", "them", "themselves", "then", "there", "there's", "these", "they", "they'd", "they'll", "they're", "they've", "this", "those", "through", "to", "too",
        "under", "until", "up",
        "very",
        "was", "we", "we'd", "we'll", "we're", "we've", "were", "what", "what's", "when", "whenever", "when's", "where", "whereas", "wherever", "where's", "whether", "which", "while", "who", "whoever", "who's", "whose", "whom", "why", "why's", "will", "with", "within", "would",
        "yes", "yet", "you", "you'd", "you'll", "you're", "you've", "your", "yours", "yourself", "yourselves",
    }

    def __init__(self, text_cleaner: TextCleaner = None):
        self.text_cleaner = text_cleaner or TextCleaner()
        self.logger = setup_logger(__name__)

    def identify_topics(
        self,
        text: str,
        content: str,
        num_topics: int,
        metadata_keywords: list[str] = None,
        url_topics: list[str] = None,
    ) -> list[tuple[str, float]]:
        metadata_keywords = metadata_keywords or []
        url_topics = url_topics or []

        phrases = self._extract_phrases(text, content)
        single_words = self._extract_important_words(text, content, metadata_keywords)
        scored_topics = self._score_items(phrases, text, metadata_keywords, url_topics, is_phrase=True)
        scored_words = self._score_items(single_words, text, metadata_keywords, url_topics, is_phrase=False)

        all_scored = {**scored_topics, **scored_words}
        sorted_topics = sorted(all_scored.items(), key=lambda x: x[1], reverse=True)
        filtered = []
        for topic, _ in sorted_topics:
            topic_lower = topic.lower().strip()

            if len(topic_lower) < 3:
                continue
            alpha_chars = len([c for c in topic if c.isalpha()])
            if alpha_chars < len(topic) * 0.5:
                continue

            filtered.append(topic)
            if len(filtered) >= num_topics:
                break

        # get more if needed
        if len(filtered) < num_topics:
            for topic, _ in sorted_topics:
                if topic in filtered:
                    continue
                filtered.append(topic)
                if len(filtered) >= num_topics:
                    break

        topics = filtered if filtered else [t for t, _ in sorted_topics[:num_topics]]

        # return topics with scores
        topic_scores = []
        for topic in topics:
            score = all_scored.get(topic, 0.0)
            topic_scores.append((self._format_topic(topic), score))

        return topic_scores

    def _extract_phrases(self, text: str, content: str) -> list[str]:
        # text = metadata + url + content (all combined)
        # content = main HTML body content only
        words = [w for w in text.split() if len(w) > 2 and w.lower() not in self.STOP_WORDS]
        phrases = []

        # if content is substantial, validate phrases appear in it
        # otherwise use all phrases from text
        content_lower = content.lower() if content and len(content) > 50 else None

        for n in range(2, 5):
            for i in range(len(words) - n + 1):
                phrase = " ".join(words[i : i + n]).lower()
                phrase_normalized = re.sub(r"\s+", " ", phrase)

                if content_lower is None or phrase_normalized in content_lower:
                    phrases.append(phrase)

        return phrases

    def _extract_important_words(self, text: str, _content: str, metadata_keywords: list[str]) -> list[str]:
        metadata_words = []
        for kw in metadata_keywords:
            for word in kw.split():
                word_clean = word.strip().lower()
                if len(word_clean) > 3 and word_clean not in self.STOP_WORDS and word_clean.isalpha():
                    metadata_words.append(word_clean)

        all_words = [
            w.lower() for w in text.split()
            if len(w) > 3 and w.lower() not in self.STOP_WORDS and w.isalpha()
        ]

        return list(set(metadata_words + all_words))

    def _score_items(
        self,
        items: list[str],
        text: str,
        metadata_keywords: list[str] = None,
        url_topics: list[str] = None,
        is_phrase: bool = False,
    ) -> dict[str, float]:
        metadata_keywords = metadata_keywords or []
        url_topics = url_topics or []

        # build sets of important words from metadata and URL
        metadata_words_set = {w.strip().lower() for kw in metadata_keywords for w in kw.split() if len(w.strip()) > 3}
        url_words_set = {w.strip().lower() for topic in url_topics for w in topic.split() if len(w.strip()) > 3}

        text_lower = text.lower()
        item_counts = Counter(items)
        scored = {}

        for item, count in item_counts.items():
            if count < 1:
                continue

            freq_score = count
            item_lower = item.lower()
            pos = text_lower.find(item_lower)

            pos_score = 5 if pos < len(text) * 0.2 else (3 if pos < len(text) * 0.5 else 1)

            if is_phrase:
                # phrase scoring: addition-based
                length = len(item.split())
                len_score = 5 - length
                scored[item] = freq_score * pos_score * len_score
            else:
                # word scoring: multiplication-based with boosts
                url_boost = 5.0 if item in url_words_set else 1.0
                meta_boost = 3.0 if item in metadata_words_set else 1.0
                scored[item] = freq_score * pos_score * meta_boost * url_boost

        return scored

    def _format_topic(self, topic: str) -> str:
        return " ".join(word.capitalize() for word in topic.split())
