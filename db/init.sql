BEGIN;

CREATE TABLE IF NOT EXISTS categories (
    id varchar(64) PRIMARY KEY CHECK (id ~ '^[a-z0-9_-]+$'),
    name varchar(100) NOT NULL CHECK (btrim(name) <> ''),
    examples text[] NOT NULL DEFAULT '{}'
);

INSERT INTO categories (id, name, examples) VALUES
    ('electronics', 'Eletrônicos', ARRAY['smartphone', 'televisão', 'fone bluetooth']),
    ('computers', 'Informática', ARRAY['notebook', 'teclado', 'monitor']),
    ('food', 'Alimentos', ARRAY['arroz', 'macarrão', 'café']),
    ('beverages', 'Bebidas', ARRAY['água', 'refrigerante', 'suco']),
    ('clothing', 'Roupas', ARRAY['camiseta', 'calça', 'jaqueta']),
    ('shoes', 'Calçados', ARRAY['tênis', 'sandália', 'bota']),
    ('home', 'Casa', ARRAY['panela', 'travesseiro', 'lâmpada']),
    ('automotive', 'Automotivo', ARRAY['óleo de motor', 'pneu', 'capacete']),
    ('other', 'Outros', ARRAY['produto sem categoria específica'])
ON CONFLICT (id) DO NOTHING;

COMMIT;
