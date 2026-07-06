CREATE TABLE IF NOT EXISTS clientes (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    email VARCHAR(160) UNIQUE NOT NULL,
    cidade VARCHAR(80) NOT NULL,
    estado CHAR(2) NOT NULL,
    criado_em DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE IF NOT EXISTS categorias (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS produtos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    categoria_id INTEGER NOT NULL REFERENCES categorias(id),
    preco NUMERIC(12, 2) NOT NULL
);

CREATE TABLE IF NOT EXISTS pedidos (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL REFERENCES clientes(id),
    data_pedido DATE NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'pago'
);

CREATE TABLE IF NOT EXISTS itens_pedido (
    id SERIAL PRIMARY KEY,
    pedido_id INTEGER NOT NULL REFERENCES pedidos(id),
    produto_id INTEGER NOT NULL REFERENCES produtos(id),
    quantidade INTEGER NOT NULL,
    preco_unitario NUMERIC(12, 2) NOT NULL
);

INSERT INTO clientes (nome, email, cidade, estado, criado_em) VALUES
('Ana Souza', 'ana@example.com', 'Sao Paulo', 'SP', CURRENT_DATE - INTERVAL '120 days'),
('Bruno Lima', 'bruno@example.com', 'Rio de Janeiro', 'RJ', CURRENT_DATE - INTERVAL '90 days'),
('Carla Mendes', 'carla@example.com', 'Belo Horizonte', 'MG', CURRENT_DATE - INTERVAL '60 days'),
('Diego Santos', 'diego@example.com', 'Curitiba', 'PR', CURRENT_DATE - INTERVAL '45 days'),
('Fernanda Alves', 'fernanda@example.com', 'Salvador', 'BA', CURRENT_DATE - INTERVAL '20 days')
ON CONFLICT (email) DO NOTHING;

INSERT INTO categorias (nome) VALUES
('Eletronicos'),
('Moveis'),
('Livros'),
('Escritorio')
ON CONFLICT (nome) DO NOTHING;

INSERT INTO produtos (nome, categoria_id, preco)
SELECT 'Notebook Pro', id, 5200.00 FROM categorias WHERE nome = 'Eletronicos'
UNION ALL SELECT 'Monitor 27', id, 1450.00 FROM categorias WHERE nome = 'Eletronicos'
UNION ALL SELECT 'Cadeira Ergonomica', id, 980.00 FROM categorias WHERE nome = 'Moveis'
UNION ALL SELECT 'Mesa Ajustavel', id, 1800.00 FROM categorias WHERE nome = 'Moveis'
UNION ALL SELECT 'Livro SQL Pratico', id, 120.00 FROM categorias WHERE nome = 'Livros'
UNION ALL SELECT 'Teclado Mecanico', id, 420.00 FROM categorias WHERE nome = 'Escritorio'
ON CONFLICT DO NOTHING;

INSERT INTO pedidos (cliente_id, data_pedido, status)
SELECT id, CURRENT_DATE - INTERVAL '5 days', 'pago' FROM clientes WHERE email = 'ana@example.com'
UNION ALL SELECT id, CURRENT_DATE - INTERVAL '12 days', 'pago' FROM clientes WHERE email = 'bruno@example.com'
UNION ALL SELECT id, CURRENT_DATE - INTERVAL '20 days', 'pago' FROM clientes WHERE email = 'carla@example.com'
UNION ALL SELECT id, CURRENT_DATE - INTERVAL '35 days', 'pago' FROM clientes WHERE email = 'diego@example.com'
UNION ALL SELECT id, CURRENT_DATE - INTERVAL '70 days', 'cancelado' FROM clientes WHERE email = 'fernanda@example.com';

INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario)
SELECT p.id, pr.id, 1, pr.preco
FROM pedidos p
JOIN clientes c ON c.id = p.cliente_id
JOIN produtos pr ON pr.nome = 'Notebook Pro'
WHERE c.email = 'ana@example.com'
UNION ALL
SELECT p.id, pr.id, 2, pr.preco
FROM pedidos p
JOIN clientes c ON c.id = p.cliente_id
JOIN produtos pr ON pr.nome = 'Monitor 27'
WHERE c.email = 'ana@example.com'
UNION ALL
SELECT p.id, pr.id, 1, pr.preco
FROM pedidos p
JOIN clientes c ON c.id = p.cliente_id
JOIN produtos pr ON pr.nome = 'Mesa Ajustavel'
WHERE c.email = 'bruno@example.com'
UNION ALL
SELECT p.id, pr.id, 3, pr.preco
FROM pedidos p
JOIN clientes c ON c.id = p.cliente_id
JOIN produtos pr ON pr.nome = 'Livro SQL Pratico'
WHERE c.email = 'carla@example.com'
UNION ALL
SELECT p.id, pr.id, 1, pr.preco
FROM pedidos p
JOIN clientes c ON c.id = p.cliente_id
JOIN produtos pr ON pr.nome = 'Cadeira Ergonomica'
WHERE c.email = 'diego@example.com'
UNION ALL
SELECT p.id, pr.id, 2, pr.preco
FROM pedidos p
JOIN clientes c ON c.id = p.cliente_id
JOIN produtos pr ON pr.nome = 'Teclado Mecanico'
WHERE c.email = 'fernanda@example.com';

