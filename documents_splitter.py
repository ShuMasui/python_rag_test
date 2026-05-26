import os
import re
from pathlib import Path


def document_splitter():
    """
    Splits Markdown files in the documents directory by periods (句点).
    
    Returns:
        list: Array of chunks, each with title prepended and split by periods.
    """
    chunks = []
    documents_dir = Path("documents")
    
    # Get all markdown files
    md_files = sorted(documents_dir.glob("*.md"))
    
    for file_path in md_files:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Extract title (first # heading or filename)
        title_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        if title_match:
            title = title_match.group(1)
        else:
            title = file_path.stem
        
        # Split by periods (。)
        sentences = content.split("。")
        
        for i, sentence in enumerate(sentences):
            # Clean up whitespace and skip empty chunks
            sentence = sentence.strip()
            if sentence:
                # Split by 500 characters if sentence is too long
                if len(sentence) > 500:
                    for j in range(0, len(sentence), 500):
                        sub_chunk = sentence[j:j+500]
                        chunk = f"【{title}】\n{sub_chunk}。"
                        chunks.append(chunk)
                else:
                    # Prepend title to each chunk
                    chunk = f"【{title}】\n{sentence}。"
                    chunks.append(chunk)
    
    return chunks


if __name__ == "__main__":
    chunks = document_splitter()
    print(f"Total chunks: {len(chunks)}\n")
    for i, chunk in enumerate(chunks[:10]):
        print(f"--- Chunk {i+1} ---")
        print(chunk[:200])
        print("...\n")
