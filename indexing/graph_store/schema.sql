CREATE TABLE IF NOT EXISTS projects (
    project_id TEXT PRIMARY KEY,
    path TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS nodes (
    id TEXT PRIMARY KEY,
    name TEXT,
    type TEXT,
    project_id TEXT,
    file_path TEXT,
    language TEXT
);

CREATE TABLE IF NOT EXISTS edges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_node TEXT,
    to_node TEXT,
    type TEXT,
    UNIQUE(from_node, to_node, type)
);
