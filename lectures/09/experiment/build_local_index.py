#!/usr/bin/env python3
"""Build an open-quri index while reusing the course repo's compatible vectors."""

from __future__ import annotations

import argparse
import asyncio
import json
import sqlite3
import time
from pathlib import Path


def _insert_material_rows(
    conn: sqlite3.Connection,
    spec: MaterialSpec,
    *,
    material_id: str,
    course_seen: set[str],
    lecture_seen: set[tuple[str, str]],
) -> None:
    if spec.course_slug not in course_seen:
        conn.execute(
            "INSERT INTO courses (slug, title, position) VALUES (?, ?, ?)",
            (spec.course_slug, spec.course_title, spec.course_position),
        )
        course_seen.add(spec.course_slug)
    lecture_key = (spec.course_slug, spec.lecture_slug)
    if lecture_key not in lecture_seen:
        conn.execute(
            "INSERT INTO lectures (course_slug, slug, title, position) VALUES (?, ?, ?, ?)",
            (
                spec.course_slug,
                spec.lecture_slug,
                spec.lecture_title,
                spec.lecture_position,
            ),
        )
        lecture_seen.add(lecture_key)
    conn.execute(
        "INSERT INTO materials "
        "(id, course_slug, lecture_slug, title, file_name, visible, position, google_drive_file_id) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (
            material_id,
            spec.course_slug,
            spec.lecture_slug,
            spec.title,
            spec.file_name,
            1 if spec.visible else 0,
            spec.position,
            spec.google_drive_file_id,
        ),
    )


async def build(
    materials_dir: Path,
    source_json: Path,
    source_index: Path,
    output_path: Path,
    *,
    batch_size: int,
    batch_pause: float,
) -> dict[str, int]:
    from src.infrastructure.chunking import chunk_text
    from src.infrastructure.index_builder import (
        MaterialSpec,
        block_uuid,
        load_manifest,
        material_uuid,
        split_text_into_blocks,
    )
    from src.infrastructure.index_db import create_index_schema
    from src.infrastructure.llm_provider import create_llm_provider
    from src.infrastructure.retrieval.sqlite_retriever import _embedding_to_blob
    from src.config import AgentSettings

    if output_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing index: {output_path}")

    specs = load_manifest(materials_dir)
    docs = {
        document["id"]: document
        for document in json.loads(source_json.read_text(encoding="utf-8"))
    }
    cached_conn = sqlite3.connect(f"file:{source_index}?mode=ro", uri=True)
    try:
        cached_embeddings = {
            page_id: embedding
            for page_id, embedding in cached_conn.execute(
                "SELECT page_id, embedding FROM chunks"
            )
        }
    finally:
        cached_conn.close()

    settings = AgentSettings()
    embedder = create_llm_provider(settings).create_embedder()
    conn = sqlite3.connect(output_path)
    try:
        create_index_schema(conn, embedding_model=embedder.model)
        course_seen: set[str] = set()
        lecture_seen: set[tuple[str, str]] = set()
        pending: list[tuple[str, int, str]] = []
        block_count = 0
        cached_count = 0

        for spec in specs:
            material_key = Path(spec.file_name).stem
            material_id = str(material_uuid(spec.course_slug, spec.lecture_slug, spec.file_name))
            _insert_material_rows(
                conn,
                spec,
                material_id=material_id,
                course_seen=course_seen,
                lecture_seen=lecture_seen,
            )

            source_doc = docs.get(material_key)
            if source_doc is not None:
                blocks = [
                    (page["id"], page["content"], page.get("page"))
                    for section in source_doc.get("content", [])
                    for page in section.get("content", [])
                ]
                material_uuid_value = material_uuid(
                    spec.course_slug, spec.lecture_slug, spec.file_name
                )
                for block_number, (page_id, content, page_number) in enumerate(blocks, start=1):
                    block_id = str(block_uuid(material_uuid_value, block_number))
                    conn.execute(
                        "INSERT INTO blocks (id, material_id, block_number, content, page_number) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (block_id, material_id, block_number, content, page_number),
                    )
                    block_count += 1
                    if page_id in cached_embeddings:
                        conn.execute(
                            "INSERT INTO chunks (block_id, chunk_idx, chunk_text, embedding) "
                            "VALUES (?, 0, ?, ?)",
                            (block_id, content, cached_embeddings[page_id]),
                        )
                        cached_count += 1
                    else:
                        pending.append((block_id, 0, content))
                continue

            text = (materials_dir / spec.file_name).read_text(encoding="utf-8")
            material_uuid_value = material_uuid(
                spec.course_slug, spec.lecture_slug, spec.file_name
            )
            for block_number, content in enumerate(split_text_into_blocks(text), start=1):
                block_id = str(block_uuid(material_uuid_value, block_number))
                conn.execute(
                    "INSERT INTO blocks (id, material_id, block_number, content, page_number) "
                    "VALUES (?, ?, ?, ?, NULL)",
                    (block_id, material_id, block_number, content),
                )
                block_count += 1
                pending.extend(
                    (block_id, chunk.chunk_idx, chunk.chunk_text)
                    for chunk in chunk_text(content)
                )

        total_chunks = cached_count
        for offset in range(0, len(pending), batch_size):
            batch = pending[offset : offset + batch_size]
            if offset:
                print(
                    f"Waiting {batch_pause:g}s before embedding batch "
                    f"{offset // batch_size + 1}; {len(batch)} chunks",
                    flush=True,
                )
                time.sleep(batch_pause)
            print(
                f"Embedding batch {offset // batch_size + 1}: {len(batch)} chunks",
                flush=True,
            )
            vectors = await embedder.embed_batch([text for _, _, text in batch])
            conn.executemany(
                "INSERT INTO chunks (block_id, chunk_idx, chunk_text, embedding) "
                "VALUES (?, ?, ?, ?)",
                [
                    (block_id, chunk_idx, text, _embedding_to_blob(vector))
                    for (block_id, chunk_idx, text), vector in zip(batch, vectors, strict=True)
                ],
            )
            total_chunks += len(batch)

        conn.commit()
        return {
            "materials": len(specs),
            "blocks": block_count,
            "cached_page_embeddings": cached_count,
            "new_embeddings": len(pending),
            "chunks": total_chunks,
        }
    finally:
        conn.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--materials-dir", type=Path, required=True)
    parser.add_argument("--source-json", type=Path, required=True)
    parser.add_argument("--source-index", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=100)
    parser.add_argument("--batch-pause", type=float, default=65)
    args = parser.parse_args()
    if args.batch_size < 1:
        parser.error("--batch-size must be positive")
    if args.batch_pause < 0:
        parser.error("--batch-pause must not be negative")

    result = asyncio.run(
        build(
            args.materials_dir,
            args.source_json,
            args.source_index,
            args.output,
            batch_size=args.batch_size,
            batch_pause=args.batch_pause,
        )
    )
    print("Index summary:", json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
