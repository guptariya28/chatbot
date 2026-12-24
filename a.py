    # Step 4: no FAQ match, so give the documents to the LLM
    best_score = 0.0
    if len(results) > 0:
        best_score = float(results[0][1])

    # the matches plus the pages around them
    context = nearby_pages(results, category, mode, PAGE_RANGE)

    sources = []
    for doc, score in results:
        name = os.path.basename(str(doc.metadata.get("source", "unknown")))
        page = None
        # only PDFs have real page numbers (stored from 0), so link to page + 1
        if name.lower().endswith(".pdf") and isinstance(doc.metadata.get("page"), int):
            page = doc.metadata["page"] + 1

        item = {"name": name, "page": page}
        if item not in sources and len(sources) < 3:      # show the 3 best sources
            sources.append(item)

    return {"route": "llm", "context": context, "sources": sources, "score": best_score}

above tool 


def nearby_pages(results, category, mode, page_range):
    hits = [doc.page_content for doc, score in results]     # the 10 matches
    text = ""

    for name in get_store_names(category, mode):
        store = load_store(name)
        if store is None:
            continue
        chunks = list(store.docstore._dict.values())

        # give every chunk a (file, place): page for PDF/PPT, chunk number for others
        places = []
        for i, chunk in enumerate(chunks):
            source = str(chunk.metadata.get("source"))
            place = i
            if source.lower().endswith((".pdf", ".pptx")):
                place = chunk.metadata.get("page", i)
            places.append((source, place))

        # where are the 10 matches?
        found = [places[i] for i, chunk in enumerate(chunks) if chunk.page_content in hits]

        # keep every chunk that is close to a match, in the same file
        for chunk, (source, place) in zip(chunks, places):
            for hit_source, hit_place in found:
                if source == hit_source and abs(place - hit_place) <= page_range:
                    text = text + chunk.page_content + "\n\n"
                    break

    return text
