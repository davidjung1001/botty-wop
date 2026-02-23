import os
from docx import Document

WORKSPACE = r"C:\Users\david\my-ai-agent\bot_files"
if not os.path.exists(WORKSPACE):
    os.makedirs(WORKSPACE)


def write_text(filename, content):
    path = os.path.join(WORKSPACE, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    return f"Successfully wrote to {filename}"


def read_any_file(filename):
    path = os.path.join(WORKSPACE, filename)
    if filename.endswith('.docx'):
        doc = Document(path)
        return "\n".join([p.text for p in doc.paragraphs])
    else:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()


def manage_word_doc(filename, title=None, content=None, mode="create"):
    path = os.path.join(WORKSPACE, filename)
    if not filename.endswith('.docx'): path += '.docx'

    if mode == "create":
        doc = Document()
        if title: doc.add_heading(title, 0)
        doc.add_paragraph(content)
        doc.save(path)
        return f"Word doc {filename} created."
    elif mode == "append":
        doc = Document(path)
        doc.add_paragraph(content)
        doc.save(path)
        return f"Added content to {filename}."

# ADD THIS PART - IT WAS MISSING!
def list_files():
    files = os.listdir(WORKSPACE)
    return f"Files: {', '.join(files)}" if files else "The workspace is empty."