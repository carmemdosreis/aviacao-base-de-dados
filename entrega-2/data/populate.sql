TRUNCATE TABLE bilhete, venda, voo, assento, aviao, aeroporto RESTART IDENTITY CASCADE;

\copy aeroporto FROM 'data/aeroporto.csv' DELIMITER ',' CSV HEADER;
\copy aviao     FROM 'data/aviao.csv'     DELIMITER ',' CSV HEADER;
\copy assento   FROM 'data/assento.csv'   DELIMITER ',' CSV HEADER;
\copy voo       FROM 'data/voo.csv'       DELIMITER ',' CSV HEADER;
\copy venda     FROM 'data/venda_original.csv'     DELIMITER ',' CSV HEADER;
\copy bilhete   FROM 'data/bilhete_original.csv'   DELIMITER ',' CSV HEADER;


-- corrigir sequência da tabela venda
SELECT setval('venda_codigo_reserva_seq', (SELECT COALESCE(MAX(codigo_reserva), 1) FROM venda), true);

-- Coorrigir sequência da tabela bilhete
SELECT setval('bilhete_id_seq', (SELECT COALESCE(MAX(id), 1) FROM bilhete), true);

\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_2.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_2.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_3.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_3.csv' DELIMITER ',' CSV HEADER;

\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_4.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_4.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_5.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_5.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_6.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_6.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_7.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_7.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_8.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_8.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_9.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_9.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_10.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_10.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_11.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_11.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_12.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_12.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_13.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_13.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_14.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_14.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_15.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_15.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_correcoes.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_correcoes.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_completa_voos_2123_2124.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_completa_voos_2123_2124.csv' DELIMITER ',' CSV HEADER;
\copy venda(codigo_reserva, nif_cliente, balcao, hora) FROM '/data/venda_regresso_final.csv' DELIMITER ',' CSV HEADER;
\copy bilhete(id, voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie) FROM '/data/bilhete_regresso_final.csv' DELIMITER ',' CSV HEADER;