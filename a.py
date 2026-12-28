# (category, mode) -> name saved in the APP_NAME column
APP_NAMES = {
    ("sap", ""): "SAP",
    ("it", ""): "IT Support",
    ("asset", ""): "Asset Management",
    ("sac", "functional"): "SAC - Functional",
    ("sac", "technical"): "SAC - Technical",
    ("knowledge", "functional"): "Knowledge Base - Functional",
    ("knowledge", "process"): "Knowledge Base - Process",
}

from csv_logger import APP_NAMES

            app_name=APP_NAMES.get((category, mode), category),    

from csv_logger import APP_NAMES

        names = list(APP_NAMES.values())
        marks = ", ".join(["%s"] * len(names))
        cursor.execute(f"""
            SELECT c.LOG_TIMESTAMP, c.USER_NAME, c.USER_EMAIL, c.APP_NAME,
                   c.QUESTION, c.ANSWER,
                   COALESCE(f.RATING, 'NA') AS RATING, c.MESSAGE_ID
            FROM {CHAT_LOG_TABLE} c
            LEFT JOIN {FEEDBACK_LOG_TABLE} f ON c.MESSAGE_ID = f.MESSAGE_ID
            WHERE c.APP_NAME IN ({marks})
        """, tuple(names))
