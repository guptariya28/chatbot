def clean_text_log(text):
    # plain text for the logs; a cleaning problem must never break the chatbot
    try:
        if text is None:
            return ""
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", str(text))  # control characters
        text = re.sub(r"\s+", " ", text)                                   # one line first
        text = re.sub(r"<li[^>]*>", "\n• ", text)                          # bullets
        text = re.sub(r"</(p|div|li|ul|ol|tr|h\d)>|<br\s*/?>", "\n", text)  # new lines
        text = re.sub(r"</t[dh]>", " | ", text)                            # table cells
        text = re.sub(r"</?[a-zA-Z][^>]*>", "", text)                      # remove other tags
        text = unescape(text)                                              # &amp; becomes &
        return re.sub(r"\s*\n\s*", "\n", text).strip()                     # no empty lines
    except Exception as error:
        print("Clean text error:", error)
        return str(text) if text is not None else ""
