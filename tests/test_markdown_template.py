import asyncio

import pytest

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.html2text import CustomHTML2Text
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator


def test_template_does_not_add_text_or_references():
    html = (
        "<p>Plans</p><template><h2>Placeholder</h2>"
        '<template><a href="/draft">Draft</a></template>Hidden</template>'
        '<p><a href="/live">Current</a></p>'
    )
    generator = DefaultMarkdownGenerator()
    result = generator.generate_markdown(html, base_url="https://example.org/")
    expected = generator.generate_markdown(
        '<p>Plans</p><p><a href="/live">Current</a></p>',
        base_url="https://example.org/",
    )
    assert result.raw_markdown == expected.raw_markdown
    assert result.references_markdown == expected.references_markdown
    assert "/live" in result.references_markdown


def test_template_can_be_explicitly_preserved():
    converter = CustomHTML2Text()
    converter.update_params(preserve_tags=["template"])
    html = "<template><span>Preview</span></template>"
    assert converter.handle(html).strip() == html


def test_unclosed_template_does_not_hide_next_document():
    converter = CustomHTML2Text()
    assert not converter.handle("<template>Placeholder").strip()
    assert converter.handle("<p>Next</p>").strip() == "Next"


def test_template_base_does_not_change_visible_link():
    html = (
        '<template><base href="https://draft.example/"></template>'
        '<a href="plans">Plans</a>'
    )
    result = DefaultMarkdownGenerator().generate_markdown(
        html, base_url="https://example.org/"
    )
    assert "https://example.org/plans" in result.raw_markdown
    assert "draft.example" not in result.raw_markdown


def test_template_inside_preserved_container_is_kept():
    converter = CustomHTML2Text()
    converter.update_params(preserve_tags=["section"])
    html = "<section><template>Preview</template></section>"
    assert converter.handle(html).strip() == html


@pytest.mark.parametrize("source", ["cleaned_html", "raw_html"])
def test_ordinary_and_declarative_templates_in_same_document(source):
    html = (
        "<html><body><template><p>Placeholder plan</p></template>"
        '<div><template shadowrootmode="open"><p>Open plan</p></template></div>'
        '<div><template shadowrootmode="CLOSED"><p>Closed plan</p></template></div>'
        '<div><template shadowrootmode="invalid"><p>Draft plan</p></template></div>'
        "<p>Regular plan</p></body></html>"
    )

    markdown = _page_markdown(html, source)
    assert "Placeholder plan" not in markdown
    assert "Draft plan" not in markdown
    assert "Open plan" in markdown
    assert "Closed plan" in markdown
    assert "Regular plan" in markdown


def _page_markdown(html, source):
    async def run():
        crawler = AsyncWebCrawler()
        config = CrawlerRunConfig(
            markdown_generator=DefaultMarkdownGenerator(content_source=source)
        )
        return await crawler.aprocess_html(
            url="https://example.org/",
            html=html,
            extracted_content=None,
            config=config,
            screenshot_data=None,
            pdf_data=None,
            verbose=False,
        )

    return asyncio.run(run()).markdown.raw_markdown


@pytest.mark.parametrize("source", ["cleaned_html", "raw_html"])
def test_template_base_does_not_override_page_url_after_cleaning(source):
    html = (
        '<html><body><div><template><base href="https://draft.example/">'
        '</template></div><p>See our <a href="plans">current plans</a></p>'
        "</body></html>"
    )
    markdown = _page_markdown(html, source)
    assert "https://example.org/plans" in markdown
    assert "draft.example" not in markdown
