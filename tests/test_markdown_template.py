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
