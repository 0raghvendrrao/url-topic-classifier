#!/usr/bin/env python3
"""
Main entry point for URL Topic Classifier
"""

import argparse
import sys

from topic_extractor import TopicExtractor

DEFAULT_MAX_CONTENT_LENGTH = 5000000


def main():
    """Main function to run the topic extractor."""
    parser = argparse.ArgumentParser(
        description="Extract relevant topics from a web page URL",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py https://example.com/article
  python main.py https://example.com/article --num-topics 15
  python main.py https://example.com/article --verbose
        """,
    )

    parser.add_argument("url", help="URL of the web page to analyze")

    parser.add_argument(
        "--num-topics", type=int, default=10, help="Number of topics to extract (default: 10)"
    )

    parser.add_argument(
        "--max-size",
        type=int,
        default=DEFAULT_MAX_CONTENT_LENGTH,
        help=f"Maximum content size in bytes (default: {DEFAULT_MAX_CONTENT_LENGTH} = 5MB)",
    )

    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    args = parser.parse_args()

    # Setup logging level
    import logging

    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)

    # Create extractor with configurable max content size
    extractor = TopicExtractor(max_content_length=args.max_size)

    try:
        print(f"Analyzing URL: {args.url}")
        print(f"Extracting {args.num_topics} topics...\n")

        topics = extractor.extract_topics(args.url, num_topics=args.num_topics)

        print(f"\nFound {len(topics)} relevant topics:\n")
        for i, (topic, score) in enumerate(topics, 1):
            print(f"  {i}. {topic} (score: {score:.2f})")

        return 0

    except ValueError as e:
        print(f"Error: Invalid input - {str(e)}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        if args.verbose:
            import traceback

            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
