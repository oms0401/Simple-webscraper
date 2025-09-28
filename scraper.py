# File: async_webcrawler_multiple_urls_example.py
import os, sys, json
import asyncio

# append 2 parent directories to sys.path to import crawl4ai
parent_dir = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
sys.path.append(parent_dir)

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
# MODIFICATION 1: Import the required classes for content filtering
from crawl4ai.content_filter_strategy import PruningContentFilter
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator


async def main():
    # Initialize the AsyncWebCrawler
    async with AsyncWebCrawler(verbose=True) as crawler:
        # List of URLs to crawl
        urls = [
            "https://www.applytexas.org/application-guide/",
        ]

        # MODIFICATION 2: Set up the Pruning filter and crawler configuration
        # Step 1: Create a pruning filter to remove boilerplate content
        prune_filter = PruningContentFilter(
            threshold=0.5,           # Higher value -> more content is pruned
            min_word_threshold=10    # Discards content blocks with fewer than 10 words
        )

        # Step 2: Create a markdown generator and insert the filter into it
        md_generator = DefaultMarkdownGenerator(content_filter=prune_filter)

        # Step 3: Create the main crawler configuration object
        config = CrawlerRunConfig(
            markdown_generator=md_generator
        )

        # Run the crawling process for multiple URLs, passing the new config
        results = await crawler.arun_many(
            urls=urls,
            config=config,  # MODIFICATION 3: Apply the configuration here
            bypass_cache=True,
            verbose=True,
        )

        # Process the results
        for result in results:
            if result.success:
                # MODIFICATION 4: Use the filtered 'fit_markdown' instead of the raw version
                raw_markdown_content = result.markdown.raw_markdown
                fit_markdown_content = result.markdown.fit_markdown # This is the cleaned content

                print(f"Successfully crawled: {result.url}")
                print(f"Title: {result.metadata.get('title', 'N/A')}")
                print(f"Raw Markdown length: {len(raw_markdown_content)} characters")
                print(f"Fit Markdown length: {len(fit_markdown_content)} characters (Pruned!)")
                print(f"Word count (from Fit Markdown): {len(fit_markdown_content.split())}")
                print(
                    f"Number of links: {len(result.links.get('internal', [])) + len(result.links.get('external', []))}"
                )
                print(f"Number of images: {len(result.media.get('images', []))}")
                print("---")

                # Append successful result to txt file using the cleaned content
                with open("common.txt", 'a', encoding='utf-8') as file:
                    file.write(fit_markdown_content)

                # Append successful result to JSON file
                result_dict = {
                    "url": result.url,
                    "title": result.metadata.get('title', 'N/A'),
                    "word_count": len(fit_markdown_content.split()), # Using word count from cleaned content
                    "links_count": len(result.links.get('internal', [])) + len(result.links.get('external', [])),
                    "images_count": len(result.media.get('images', [])),
                    "success": True
                }
                with open("scraper.json", 'a') as file:
                    file.write(json.dumps(result_dict) + '\n')

            else:
                print(f"Failed to crawl: {result.url}")
                print(f"Error: {result.error_message}")
                print("---")

                # Append failed result to both files
                with open("scraper.txt", 'a') as file:
                    file.write(f"Failed URL: {result.url}\n")
                    file.write(f"Error: {result.error_message}\n")
                    file.write("---\n")

                result_dict = {
                    "url": result.url,
                    "error": result.error_message,
                    "success": False
                }
                with open("scraper.json", 'a') as file:
                    file.write(json.dumps(result_dict) + '\n')


if __name__ == "__main__":
    asyncio.run(main())