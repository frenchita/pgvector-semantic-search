CREATE TABLE IF NOT EXISTS documents (
    id integer PRIMARY KEY,
    title text NOT NULL,
    body text NOT NULL,
    search_text tsvector GENERATED ALWAYS AS
        (to_tsvector('spanish', title || ' ' || body)) STORED,
    embedding vector(384) NOT NULL
);
