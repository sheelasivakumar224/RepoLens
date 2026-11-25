from pathlib import Path

from app.schemas.chunk import Chunk

from app.services.chunking.chunking_utils import count_tokens, split_oversized_content

def extract_markdown_sections(content: str) -> list[dict]:
    lines = content.splitlines()

    sections = []
    current_section = None

    inside_code_block = False
    code_fence_char = None
    code_fence_length = 0

    for line_number, line in enumerate(lines, start=1):
        stripped_line = line.lstrip()

        fence_char = stripped_line[0] if stripped_line else ""

        if fence_char in ("`", "~"):
            fence_length = len(stripped_line) - len(
                stripped_line.lstrip(fence_char)
            )

            if fence_length >= 3:
                if not inside_code_block:
                    inside_code_block = True
                    code_fence_char = fence_char
                    code_fence_length = fence_length

                elif (
                    fence_char == code_fence_char
                    and fence_length >= code_fence_length
                    and not stripped_line[fence_length:].strip()
                ):
                    inside_code_block = False
                    code_fence_char = None
                    code_fence_length = 0

                if current_section:
                    current_section["content"] += "\n" + line

                    if line.strip():
                        current_section["end_line"] = line_number

                continue
        if inside_code_block:
            if current_section:
                current_section["content"] += "\n" + line

                if line.strip():
                    current_section["end_line"] = line_number

            continue
        

        if stripped_line.startswith("#"):
            heading_level = len(stripped_line) - len(
                stripped_line.lstrip("#")
            )
            

            if (
                1 <= heading_level <= 6
                and len(stripped_line) > heading_level
                and stripped_line[heading_level] == " "
            ):
                if current_section:
                    sections.append(current_section)

                heading = stripped_line[heading_level:].strip()

                current_section = {
                    "name": heading,
                    "heading_level": heading_level,
                    "start_line": line_number,
                    "end_line": line_number,
                    "content": line
                }

                continue

        if current_section:
            current_section["content"] += "\n" + line
            if line.strip():
                current_section["end_line"] = line_number

        elif line.strip():
            if not sections or sections[-1]["name"] != "Introduction":
                current_section = {
                    "name": "Introduction",
                    "heading_level": 0,
                    "start_line": line_number,
                    "end_line": line_number,
                    "content": line
                }
            else:
                current_section["content"] += "\n" + line
                current_section["end_line"] = line_number

    if current_section:
        sections.append(current_section)

    return sections

def extract_rst_sections(content: str) -> list[dict]:
    lines = content.splitlines()

    sections = []
    current_section = None

    heading_styles = {}

    allowed_adornment_chars = {
        "=", "-", "~", "^", '"', "#", "*", "+",
        "_", ":", "'", "`", "<", ">"
    }

    for line_number, line in enumerate(lines, start=1):
        stripped_line = line.strip()

        if (stripped_line and line_number < len(lines) - 1):
            next_line = lines[line_number].strip()
            following_line = lines[line_number + 1].strip()

            if (
                len(set(stripped_line)) == 1
                and stripped_line[0] in allowed_adornment_chars
                and next_line
                and following_line
                and len(set(following_line)) == 1
                and following_line[0] == stripped_line[0]
                and len(stripped_line) >= len(next_line)
                and len(following_line) >= len(next_line)
            ):
                continue

        is_heading = 0
        heading = ""
        heading_level = 0
        current_heading_start = False

        if stripped_line and line_number < len(lines):

            next_line = lines[line_number].strip()

            if next_line:
                adornment_char = next_line[0]

                if (
                    adornment_char in allowed_adornment_chars
                    and len(set(next_line)) == 1
                    and len(next_line) >= len(stripped_line)
                ):
                    is_heading = True
                    heading = stripped_line
                    has_overline = False

                    if line_number >= 2:

                        previous_line = lines[line_number - 2].strip()

                        if (
                            previous_line
                            and len(set(previous_line)) == 1
                            and previous_line[0] == adornment_char
                            and len(previous_line) >= len(stripped_line)
                        ):
                            has_overline = True
                            current_heading_start = True

                    heading_style = (adornment_char, has_overline)

                    if heading_style not in heading_styles:
                        heading_styles[heading_style] = len(heading_styles) + 1

                    heading_level = heading_styles[heading_style]

        if is_heading:

            if current_section:
                sections.append(current_section)

            if current_heading_start:
                current_section = {
                    "name": heading,
                    "heading_level": heading_level,
                    "start_line": line_number,
                    "end_line": line_number + 1,
                    "content": (
                        lines[line_number - 2]
                        + "\n"
                        + line
                        + "\n"
                        + lines[line_number]
                    )
                }
            else:
                current_section = {
                    "name": heading,
                    "heading_level": heading_level,
                    "start_line": line_number,
                    "end_line": line_number + 1,
                    "content": line + "\n" + lines[line_number]
                }

            continue

        if current_section:
            current_section["content"] += "\n" + line

            if line.strip():
                current_section["end_line"] = line_number

        elif line.strip():
            current_section = {
                "name": "Introduction",
                "heading_level": 0,
                "start_line": line_number - 1 if current_heading_start else line_number,
                "end_line": line_number,
                "content": line
            }

    if current_section:
        sections.append(current_section)

    return sections

def extract_text_paragraphs(content: str) -> list[dict]:
    lines = content.splitlines()

    paragraphs = []
    current_paragraph = []

    start_line = None

    for line_number, line in enumerate(lines, start = 1):
        
        if line.strip():
            if start_line is None:
                start_line = line_number

            current_paragraph.append(line)
        else:
            if current_paragraph:
                paragraphs.append({
                    "name": f"Paragraph {len(paragraphs) + 1}",
                    "heading_level" : 0,
                    "start_line": start_line,
                    "end_line": line_number - 1,
                    "content": "\n".join(current_paragraph)
                })

                current_paragraph = []
                start_line = None

    if current_paragraph:
        paragraphs.append({
            "name": f"Paragraph {len(paragraphs)+1}",
            "heading_level": 0,
            "start_line": start_line,
            "end_line": len(lines),
            "content": "\n".join(current_paragraph)
        })

    return paragraphs

def process_documentation_sections(
    sections: list[dict],
    extracted_file: dict,
    repository_name: str,
    language: str,
    chunk_type: str 
) -> list[Chunk]:
    chunks = []
    chunk_index = 0

    for section in sections:
        content = section["content"]

        if count_tokens(content) > 254:
            content_parts = split_oversized_content(content)
        else:
            content_parts = [content]

        for content_part in content_parts:
            chunk = Chunk(
                repository_name=repository_name,
                file_path=extracted_file["path"],
                language=language,
                chunk_index=chunk_index,
                chunk_type=chunk_type,
                name=section["name"],
                parent_name=None,
                start_line=section["start_line"],
                end_line = section["end_line"],
                content=content_part
            )

            chunks.append(chunk)
            chunk_index += 1

    return chunks

def chunk_documentation_file(
    extracted_file: dict,
    repository_name: str
) -> list[Chunk]:

    extension = extracted_file["extension"]

    if extension == ".md":
        sections = extract_markdown_sections(extracted_file["content"])
        language = "markdown"
        chunk_type = "section"
    elif extension == ".rst":
        sections = extract_rst_sections(extracted_file["content"])
        language = "restructuredtext"
        chunk_type = "section"
    elif extension == ".txt":
        sections = extract_text_paragraphs(extracted_file["content"])
        language = "text"
        chunk_type = "paragraph"
    else:
        return []

    return process_documentation_sections(
        sections=sections,
        extracted_file=extracted_file,
        repository_name=repository_name,
        language=language,
        chunk_type=chunk_type
    )