from app.services.chunking.documentation_chunker import extract_markdown_sections, extract_rst_sections, extract_text_paragraphs, process_documentation_sections, chunk_documentation_file

def test_extract_markdown_sections():
    content = """# Introduction

    This is the introduction.

    ## Installation

    Install the required packages.

    ### Windows

    Run the installation command.
    """

    sections = extract_markdown_sections(content)

    assert len(sections) == 3

    assert sections[0]["name"] == "Introduction"
    assert sections[0]["heading_level"] == 1
    assert "This is the introduction." in sections[0]["content"]

    assert sections[1]["name"] == "Installation"
    assert sections[1]["heading_level"] == 2
    assert "Install the required packages." in sections[1]["content"]

    assert sections[2]["name"] == "Windows"
    assert sections[2]["heading_level"] == 3
    assert "Run the installation command." in sections[2]["content"]

def test_extract_markdown_content_before_first_heading():
    content = """This documentation explains the project.

It covers installation and usage.

# Installation

Install the required packages.
"""

    sections = extract_markdown_sections(content)

    assert len(sections) == 2

    assert sections[0]["name"] == "Introduction"
    assert sections[0]["heading_level"] == 0
    assert sections[0]["start_line"] == 1
    assert sections[0]["end_line"] == 3
    assert "This documentation explains the project." in sections[0]["content"]
    assert "It covers installation and usage." in sections[0]["content"]

    assert sections[1]["name"] == "Installation"
    assert sections[1]["heading_level"] == 1
    assert sections[1]["start_line"] == 5
    assert "Install the required packages." in sections[1]["content"]

def test_extract_markdown_sections_ignores_invalid_headings():
    content = """# Valid Heading

Some content.

####### Invalid Seven Level Heading

##NoSpaceHeading

More content.
"""

    sections = extract_markdown_sections(content)

    assert len(sections) == 1

    assert sections[0]["name"] == "Valid Heading"
    assert sections[0]["heading_level"] == 1

    assert "####### Invalid Seven Level Heading" in sections[0]["content"]
    assert "##NoSpaceHeading" in sections[0]["content"]
    assert "More content." in sections[0]["content"]

def test_extract_markdown_sections_ignores_headings_inside_code_blocks():
    content = """# Installation

    Example configuration:

    ```markdown
    # This is not a real heading

    Install the package.
    ```
    ## Usage
    Run the application.
    """

    sections = extract_markdown_sections(content)

    assert len(sections) == 2

    assert sections[0]["name"] == "Installation"
    assert "# This is not a real heading" in sections[0]["content"]
    assert "Install the package." in sections[0]["content"]

    assert sections[1]["name"] == "Usage"
    assert "Run the application." in sections[1]["content"]

def test_extract_markdown_sections_handles_different_fence_lengths():
    content = """# Examples

        ````markdown
        # Not a heading
        ````

        ```python
        print("Hello")
        ```

        ## Installation
        Install the package.
    """
    sections = extract_markdown_sections(content)

    assert len(sections) == 2

    assert sections[0]["name"] == "Examples"
    assert "# Not a heading" in sections[0]["content"]
    assert 'print("Hello")' in sections[0]["content"]

    assert sections[1]["name"] == "Installation"
    assert "Install the package." in sections[1]["content"]

def test_extract_markdown_sections_ignores_headings_inside_tilde_code_blocks():
    content = """# Examples
        ~~~python
        # Not a heading
        print("Hello")
        ~~~

        ## Usage

        Run the application.
        """

    sections = extract_markdown_sections(content)

    assert len(sections) == 2

    assert sections[0]["name"] == "Examples"
    assert "# Not a heading" in sections[0]["content"]

    assert sections[1]["name"] == "Usage"
    assert "Run the application." in sections[1]["content"]

def test_extract_markdown_content_without_headings():
    content = """This is the first paragraph.

    This is the second paragraph.

    This is the third paragraph.
    """

    sections = extract_markdown_sections(content)

    assert len(sections) == 1

    assert sections[0]["name"] == "Introduction"
    assert sections[0]["heading_level"] == 0
    assert sections[0]["start_line"] == 1
    assert sections[0]["end_line"] == 5

    assert "This is the first paragraph." in sections[0]["content"]
    assert "This is the second paragraph." in sections[0]["content"]
    assert "This is the third paragraph." in sections[0]["content"]

def test_extract_markdown_sections_does_not_close_longer_fence_with_shorter_fence():
    content = """# Examples

        ````markdown
        # Not a heading
        ````

        ```python
        print("Hello")
        ## Still inside code block
        ```

        ## Installation

        Install the package.
        """

    sections = extract_markdown_sections(content)

    assert len(sections) == 2

    assert sections[0]["name"] == "Examples"
    assert "# Not a heading" in sections[0]["content"]
    assert "## Still inside code block" in sections[0]["content"]

    assert sections[1]["name"] == "Installation"
    assert "Install the package." in sections[1]["content"]

def test_extract_rst_sections():
    content = """Introduction
============

This is the introduction.

Installation
------------

Install the required packages.

Windows
~~~~~~~

Run the installation command.
"""

    sections = extract_rst_sections(content)

    assert len(sections) == 3

    assert sections[0]["name"] == "Introduction"
    assert sections[0]["heading_level"] == 1
    assert "This is the introduction." in sections[0]["content"]

    assert sections[1]["name"] == "Installation"
    assert sections[1]["heading_level"] == 2
    assert "Install the required packages." in sections[1]["content"]

    assert sections[2]["name"] == "Windows"
    assert sections[2]["heading_level"] == 3
    assert "Run the installation command." in sections[2]["content"]

def test_extract_rst_content_before_first_heading():
    content = """This is introductory content.

More introductory information.

Installation
============

Install the required packages.
"""

    sections = extract_rst_sections(content)

    assert len(sections) == 2

    assert sections[0]["name"] == "Introduction"
    assert sections[0]["heading_level"] == 0
    assert sections[0]["start_line"] == 1
    assert sections[0]["end_line"] == 3

    assert "This is introductory content." in sections[0]["content"]
    assert "More introductory information." in sections[0]["content"]

    assert sections[1]["name"] == "Installation"
    assert sections[1]["heading_level"] == 1
    assert sections[1]["start_line"] == 5

def test_extract_rst_sections_reuses_heading_styles():
    content = """First Section
~~~~~~~~~~~~~

First section content.

Second Section
==============

Second section content.

Third Section
-------------

Third section content.

Fourth Section
~~~~~~~~~~~~~~

Fourth section content.
"""

    sections = extract_rst_sections(content)

    assert len(sections) == 4

    assert sections[0]["heading_level"] == 1
    assert sections[1]["heading_level"] == 2
    assert sections[2]["heading_level"] == 3
    assert sections[3]["heading_level"] == 1

def test_extract_rst_sections_ignores_invalid_headings():
    content = """Introduction
============

This is normal content.

Short Title
---

Another normal paragraph.

Installation
------------

Install the package.
"""

    sections = extract_rst_sections(content)

    assert len(sections) == 2

    assert sections[0]["name"] == "Introduction"
    assert "Short Title" in sections[0]["content"]
    assert "Another normal paragraph." in sections[0]["content"]

    assert sections[1]["name"] == "Installation"
    assert "Install the package." in sections[1]["content"]

def test_extract_rst_content_without_headings():
    content = """This is the first paragraph.

This is the second paragraph.

This is the third paragraph.
"""

    sections = extract_rst_sections(content)

    assert len(sections) == 1

    assert sections[0]["name"] == "Introduction"
    assert sections[0]["heading_level"] == 0
    assert sections[0]["start_line"] == 1
    assert sections[0]["end_line"] == 5

    assert "This is the first paragraph." in sections[0]["content"]
    assert "This is the second paragraph." in sections[0]["content"]
    assert "This is the third paragraph." in sections[0]["content"]

def test_extract_rst_sections_with_overline_headings():
    content = """================
Installation
================

Install the required packages.

Usage
=====

Run the application.
"""

    sections = extract_rst_sections(content)

    assert len(sections) == 2

    assert sections[0]["name"] == "Installation"
    assert sections[0]["heading_level"] == 1
    assert "Install the required packages." in sections[0]["content"]

    assert sections[1]["name"] == "Usage"
    assert sections[1]["heading_level"] == 2
    assert "Run the application." in sections[1]["content"]

def test_extract_rst_empty_content():
    sections = extract_rst_sections("")

    assert sections == []

def test_extract_rst_whitespace_only_content():
    content = """

    
    
    
    """

    sections = extract_rst_sections(content)

    assert sections == []

def test_extract_text_paragraphs():
    content =  """RepoLens AI

RepoLens AI is a code understanding application.

It helps developers understand GitHub repositories.

The application uses RAG to retrieve relevant code.
"""

    paragraphs = extract_text_paragraphs(content)
    assert len(paragraphs) == 4

    assert paragraphs[0]["name"] == "Paragraph 1"
    assert paragraphs[0]["content"] == "RepoLens AI"
    assert paragraphs[0]["start_line"] == 1
    assert paragraphs[0]["end_line"] == 1

    assert paragraphs[1]["name"] == "Paragraph 2"
    assert paragraphs[1]["content"] == (
        "RepoLens AI is a code understanding application."
    )
    assert paragraphs[1]["start_line"] == 3
    assert paragraphs[1]["end_line"] == 3

    assert paragraphs[1]["name"] == "Paragraph 2"
    assert paragraphs[1]["content"] == (
        "RepoLens AI is a code understanding application."
    )
    assert paragraphs[1]["start_line"] == 3
    assert paragraphs[1]["end_line"] == 3

    assert paragraphs[2]["name"] == "Paragraph 3"
    assert paragraphs[2]["start_line"] == 5

    assert paragraphs[3]["name"] == "Paragraph 4"
    assert paragraphs[3]["start_line"] == 7

def test_extract_text_paragraphs_handles_multiple_blank_lines():
    content = """First paragraph.



Second paragraph.


Third paragraph.
"""

    paragraphs = extract_text_paragraphs(content)

    assert len(paragraphs) == 3

    assert paragraphs[0]["content"] == "First paragraph."
    assert paragraphs[1]["content"] == "Second paragraph."
    assert paragraphs[2]["content"] == "Third paragraph."

    assert paragraphs[0]["start_line"] == 1
    assert paragraphs[1]["start_line"] == 5
    assert paragraphs[2]["start_line"] == 8

def test_extract_text_paragraphs_preserves_line_breaks():
    content = """RepoLens AI is a code understanding application.
It helps developers understand repositories.
It uses retrieval augmented generation.

The application supports multiple file types.
"""

    paragraphs = extract_text_paragraphs(content)

    assert len(paragraphs) == 2

    assert paragraphs[0]["content"] == (
        "RepoLens AI is a code understanding application.\n"
        "It helps developers understand repositories.\n"
        "It uses retrieval augmented generation."
    )

    assert paragraphs[0]["start_line"] == 1
    assert paragraphs[0]["end_line"] == 3

    assert paragraphs[1]["start_line"] == 5
    assert paragraphs[1]["end_line"] == 5

def test_extract_text_paragraphs_ignores_leading_and_trailing_blank_lines():
    content = """


First paragraph.

Second paragraph.


"""

    paragraphs = extract_text_paragraphs(content)

    assert len(paragraphs) == 2

    assert paragraphs[0]["name"] == "Paragraph 1"
    assert paragraphs[0]["start_line"] == 4
    assert paragraphs[0]["end_line"] == 4

    assert paragraphs[1]["name"] == "Paragraph 2"
    assert paragraphs[1]["start_line"] == 6
    assert paragraphs[1]["end_line"] == 6

def test_extract_text_empty_content():
    paragraphs = extract_text_paragraphs("")

    assert paragraphs == []

def test_extract_text_whitespace_only_content():
    content = """



    """

    paragraphs = extract_text_paragraphs(content)

    assert paragraphs == []


def test_process_documentation_sections_creates_chunks():
    sections = [
        {
            "name": "Introduction",
            "heading_level": 0,
            "start_line": 1,
            "end_line": 3,
            "content": "This is the introduction."
        },
        {
            "name": "Installation",
            "heading_level": 2,
            "start_line": 5,
            "end_line": 7,
            "content": "Install the required dependencies."
        }
    ]

    extracted_file = {
        "path": "README.md",
        "content": "",
        "extension": ".md"
    }

    chunks = process_documentation_sections(
        sections=sections,
        extracted_file=extracted_file,
        repository_name="test-repo",
        language="markdown",
        chunk_type="section"
    )

    assert len(chunks) == 2

    assert chunks[0].chunk_index == 0
    assert chunks[0].name == "Introduction"
    assert chunks[0].start_line == 1
    assert chunks[0].end_line == 3

    assert chunks[1].chunk_index == 1
    assert chunks[1].name == "Installation"
    assert chunks[1].start_line == 5
    assert chunks[1].end_line == 7

    assert chunks[0].repository_name == "test-repo"
    assert chunks[0].file_path == "README.md"
    assert chunks[0].language == "markdown"
    assert chunks[0].chunk_type == "section"

def test_process_documentation_sections_splits_oversized_content():
    sections = [
        {
            "name": "Installation",
            "heading_level": 2,
            "start_line": 1,
            "end_line": 20,
            "content": " ".join(["installation"] * 400)
        }
    ]

    extracted_file = {
        "path": "README.md",
        "content": "",
        "extension": ".md"
    }

    chunks = process_documentation_sections(
        sections=sections,
        extracted_file=extracted_file,
        repository_name="test-repo",
        language="markdown",
        chunk_type="section"
    )

    assert len(chunks) > 1

    assert all(chunk.name == "Installation" for chunk in chunks)
    assert all(chunk.start_line == 1 for chunk in chunks)
    assert all(chunk.end_line == 20 for chunk in chunks)

    assert [chunk.chunk_index for chunk in chunks] == list(range(len(chunks)))

    assert all(chunk.content for chunk in chunks)


def test_process_documentation_sections_returns_empty_list():
    sections = []

    extracted_file = {
        "path": "README.md",
        "content": "",
        "extension": ".md"
    }

    chunks = process_documentation_sections(
        sections=sections,
        extracted_file=extracted_file,
        repository_name="test-repo",
        language="markdown",
        chunk_type="section"
    )

    assert chunks == []


def test_chunk_documentation_file_handles_markdown():
    extracted_file = {
        "path": "README.md",
        "content": """# Introduction

This project explains how to use the application.

## Installation

Install the required dependencies.
""",
        "extension": ".md"
    }

    chunks = chunk_documentation_file(
        extracted_file=extracted_file,
        repository_name="test-repo"
    )

    assert len(chunks) == 2

    assert chunks[0].name == "Introduction"
    assert chunks[0].language == "markdown"
    assert chunks[0].chunk_type == "section"

    assert chunks[1].name == "Installation"
    assert chunks[1].language == "markdown"
    assert chunks[1].chunk_type == "section"

    assert [chunk.chunk_index for chunk in chunks] == [0, 1]


def test_chunk_documentation_file_handles_rst():
    extracted_file = {
        "path": "CONTRIBUTING.rst",
        "content": """Introduction
============

This project welcomes contributions.

Installation
------------

Install the required dependencies.
""",
        "extension": ".rst"
    }

    chunks = chunk_documentation_file(
        extracted_file=extracted_file,
        repository_name="test-repo"
    )

    assert len(chunks) == 2

    assert chunks[0].name == "Introduction"
    assert chunks[0].language == "restructuredtext"
    assert chunks[0].chunk_type == "section"

    assert chunks[1].name == "Installation"
    assert chunks[1].language == "restructuredtext"
    assert chunks[1].chunk_type == "section"

    assert [chunk.chunk_index for chunk in chunks] == [0, 1]


def test_chunk_documentation_file_handles_txt():
    extracted_file = {
        "path": "NOTES.txt",
        "content": """This is the first paragraph.
It contains multiple lines.

This is the second paragraph.
""",
        "extension": ".txt"
    }

    chunks = chunk_documentation_file(
        extracted_file=extracted_file,
        repository_name="test-repo"
    )

    assert len(chunks) == 2

    assert chunks[0].name == "Paragraph 1"
    assert chunks[0].language == "text"
    assert chunks[0].chunk_type == "paragraph"

    assert chunks[1].name == "Paragraph 2"
    assert chunks[1].language == "text"
    assert chunks[1].chunk_type == "paragraph"

    assert [chunk.chunk_index for chunk in chunks] == [0, 1]


def test_chunk_documentation_file_ignores_unsupported_extension():
    extracted_file = {
        "path": "config.json",
        "content": '{"name": "test"}',
        "extension": ".json"
    }

    chunks = chunk_documentation_file(
        extracted_file=extracted_file,
        repository_name="test-repo"
    )

    assert chunks == []
