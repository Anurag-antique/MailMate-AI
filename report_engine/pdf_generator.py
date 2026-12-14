
def format_inline_markdown(text):
    """Convert basic Markdown formatting into ReportLab formatting."""

    from xml.sax.saxutils import escape
    import re

    text = escape(text)

    # Bold text: **text**
    text = re.sub(
        r"\*\*(.+?)\*\*",
        r"<b>\1</b>",
        text
    )

    # Italic text: *text*
    text = re.sub(
        r"(?<!\*)\*([^*]+)\*(?!\*)",
        r"<i>\1</i>",
        text
    )

    # Inline code: `text`
    text = re.sub(
        r"`([^`]+)`",
        r'<font name="Courier">\1</font>',
        text
    )

    return text


def add_analysis_text(story, content, styles):
    """Convert Gemini's Markdown response into a readable PDF."""

    import re
    from reportlab.platypus import Paragraph, Spacer

    for line in content.splitlines():

        line = line.strip()

        if not line:
            story.append(Spacer(1, 5))
            continue

        # Remove Markdown heading markers
        heading_match = re.match(r"^#{1,6}\s+(.+)$", line)

        if heading_match:
            heading = heading_match.group(1).strip()

            story.append(
                Paragraph(
                    format_inline_markdown(heading),
                    styles["SectionHeading"]
                )
            )
            continue

        # Numbered sections
        numbered_match = re.match(r"^(\d+)[.)]\s+(.+)$", line)

        if numbered_match:
            number = numbered_match.group(1)
            text = numbered_match.group(2)

            story.append(
                Paragraph(
                    f"<b>{number}.</b> {format_inline_markdown(text)}",
                    styles["SectionHeading"]
                )
            )
            continue

        # Bullet points
        if re.match(r"^[-*•]\s+", line):

            bullet_text = re.sub(r"^[-*•]\s+", "", line)

            story.append(
                Paragraph(
                    "&#8226; " + format_inline_markdown(bullet_text),
                    styles["ReportBody"]
                )
            )
            continue

        # Normal text
        story.append(
            Paragraph(
                format_inline_markdown(line),
                styles["ReportBody"]
            )
        )
