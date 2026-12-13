#!/usr/bin/python3
# Copyright (c) BDist Development Team
# Distributed under the terms of the Modified BSD License.
import os
import re
from logging.config import dictConfig

from flask import Flask, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from psycopg.rows import namedtuple_row
from psycopg_pool import ConnectionPool
from datetime import datetime



dictConfig(                 ## para fechar a conexão se existir — ( em caso em que deixarmos de usar 'with')
    {
        "version": 1,
        "formatters": {
            "default": {
                "format": "[%(asctime)s] %(levelname)s in %(module)s:%(lineno)s - %(funcName)20s(): %(message)s",
            }
        },
        "handlers": {
            "wsgi": {
                "class": "logging.StreamHandler",
                "stream": "ext://flask.logging.wsgi_errors_stream",
                "formatter": "default",
            }
        },
        "root": {"level": "DEBUG", "handlers": ["wsgi"]},
    }
)

RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")

app = Flask(__name__)       # cria a aplicação Flask.
app.config.from_prefixed_env()
log = app.logger
limiter = Limiter(      # define limites padrao: no maximo 200 pedidos por dia e 50 por hora por IP.
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"],
    storage_uri=RATELIMIT_STORAGE_URI,
)

# use  tthe DATABASE_URL environment variable if it exists, otherwise use the default.
# Use the format postgres://username:password@hostname/database_name to connect to the database.
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://postgres:aviacao@localhost:5432/aviacao")

# criação de um pool de conexoes com PostgreSQL para maior eficiencia
pool = ConnectionPool(
    conninfo=DATABASE_URL,
    kwargs={
        "autocommit": True,  # caso seja True, não inicia transações automaticamente
        "row_factory": namedtuple_row,
    },
    min_size=4,     # o mínimo de conexões mantidas ativas
    max_size=10,    # máximo de conexões simultâneas
    open=True,
    # check=ConnectionPool.check_connection,                # para verificação ativa das conexões
    name="postgres_pool",
    timeout=20,                                              # tempo mAximo de espera por uma conexão antes de lançar erro
)


def is_decimal(s):
    """Returns True if string is a parseable float number."""
    try:
        float(s)
        return True
    except ValueError:
        return False

#ponto 1
@limiter.limit("1 per second")                      # limita a 1 pedido por segundo por IP para evitar 'abuso'
@app.route("/", methods=("GET",))
def lista_aeroportos():
    """
    Lista todas os aeroportos (nome e cidade).
    """
    try:
         # estabelecer ligação ao PostgreSQL através do pool
        with pool.connection() as conn:
            with conn.cursor() as cur:
                aeroporto = cur.execute(            # execute a consulta ordenada por cidade e nome
                    """
                    SELECT nome, cidade
                    FROM aeroporto ORDER BY cidade, nome;

                    """,
                    {},
                ).fetchall()
    except Exception as e:                          # caso ocorra um erro, regista no log e responda com erro 500
       
       app.logger.debug("%s : %s", type(e), e)
       return jsonify({'Erro':' Erro interno do servidor'}), 500 

    return jsonify(aeroporto), 200                  # resposta de sucesso (200) com lista de aeroportos

# ponto 2
@limiter.limit("1 per second")
@app.route("/voos/<partida>/", methods=("GET",))
def listar_voos_proximas_12h(partida):
    """
    Lista todos os voos (número de série do avião, hora de partida e aeroporto de chegada)
    que partem do aeroporto com CÓDIGO <partida> até 12 horas após o momento da consulta.
    """

    app.logger.debug(f"Pedido recebido para voos de '{partida}' para '{chegada}'.")
    
    try:
        with pool.connection() as conn:
            with conn.cursor() as cur:

                #verificar se o aeroporto de partida existe
                cur.execute("SELECT 1 FROM aeroporto WHERE codigo = %(codigo)s", {'codigo': partida})
                if cur.fetchone() is None:
                    return jsonify({'erro': f'Aeroporto de partida "{partida}" não existe na base de dados.'}), 400

                ret = cur.execute(          # para consultar os voos que partem do aeroporto dado nas próximas 12h
                    """
                    SELECT 
                        v.no_serie, 
                        to_char(v.hora_partida, 'YYYY-MM-DD HH24:MI:SS') AS hora_partida,
                        v.chegada
                    FROM voo v
                    JOIN aeroporto a ON v.partida = a.codigo
                    WHERE a.codigo = %(partida)s
                      AND v.hora_partida BETWEEN NOW() AND NOW() + INTERVAL '12 hours'
                    ORDER BY v.hora_partida ASC;
                    """,
                    { 'partida': partida }
                ).fetchall()

                app.logger.debug("listar_voos_proximas_12h(): Voos encontrados: %s", cur.rowcount)

                if cur.rowcount == 0:
                    return jsonify({'erro': 'Nenhum voo com partida desse aeroporto nas próximas 12 horas.'}), 404

    except Exception as e:
        app.logger.debug("Erro: %s : %s", type(e), e)
        return jsonify({'Erro': 'Erro interno do servidor'}), 500

    # Organizar resultado por número de série
    res = {}
    for no_serie, hora_partida, chegada in ret:
        if no_serie not in res:
            res[no_serie] = []
        res[no_serie].append({'hora_partida': hora_partida, 'chegada': chegada})

    return jsonify(res), 200


@app.route("/voos/<partida>/<chegada>/", methods=("GET",))
def voos_disponiveis(partida, chegada):
    """
    Lista os próximos três voos (número de série e hora de partida) entre o aeroporto de <partida>
    e o aeroporto de <chegada> para os quais ainda há bilhetes disponíveis (sem check-in).
    """
    app.logger.debug(f"Pedido recebido para voos de '{partida}' para '{chegada}'.")

    try:
        with pool.connection() as conn:
            with conn.cursor() as cur:

                #verificar se o aeroporto de partida existe
                cur.execute("SELECT 1 FROM aeroporto WHERE codigo = %(codigo)s", {'codigo': partida})
                if cur.fetchone() is None:
                    return jsonify({'erro': f'Aeroporto de partida "{partida}" não existe na base de dados.'}), 400
                
                #verificar se o aeroporto de chegada existe
                cur.execute("SELECT 1 FROM aeroporto WHERE codigo = %(codigo)s", {'codigo': chegada})
                if cur.fetchone() is None:
                    return jsonify({'erro': f'Aeroporto de chegada "{chegada}" não existe na base de dados.'}), 400

                ret = cur.execute(
                    """
                    SELECT v.no_serie, 
                           TO_CHAR(v.hora_partida, 'YYYY-MM-DD HH24:MI:SS') AS partida
                    FROM voo v
                    WHERE v.partida = %(partida)s
                      AND v.chegada = %(chegada)s
                      AND v.hora_partida > NOW()
                      AND EXISTS (
                          SELECT 1
                          FROM bilhete b
                          WHERE b.voo_id = v.id
                            AND b.lugar IS NULL
                      )
                    ORDER BY v.hora_partida
                    LIMIT 3;
                    """,
                    { 'partida': partida, 'chegada': chegada }
                ).fetchall()

                if cur.rowcount == 0:
                    return jsonify({'erro': 'Não há voos com bilhetes disponíveis entre os aeroportos indicados.'}), 400

    except Exception as e:
        app.logger.debug("%s : %s", type(e), e)
        return jsonify({'Erro': 'erro interno do servidor'}), 500

    # Organizar o resultado como lista por número de série
    res = {}
    for no_serie, partida_str in ret:
        if no_serie not in res:
            res[no_serie] = []
        res[no_serie].append(partida_str)

    return jsonify(res), 200


@limiter.limit("1 per second")
@app.route("/compra/<int:voo_id>", methods=["POST"])
def compra_voo(voo_id):
    """
    Faz uma compra de um ou mais bilhetes para o <voo>, populando as tabelas <venda> e <bilhete>.
    Espera um JSON no corpo do pedido com o seguinte formato:
    {
        "nif": "123456789",
        "bilhetes": [
            { "nome": "João Silva", "prim_classe": true },
            ...
        ]
    }
    """

    data = request.get_json()
    nif = data.get("nif")
    bilhetes = data.get("bilhetes")

    # Validações básicas
    if not re.fullmatch(r"\d{9}", str(nif)):
        return jsonify({'Erro': 'NIF inválido (deve ter 9 dígitos)'}), 400

    if not isinstance(bilhetes, list) or len(bilhetes) == 0:
        return jsonify({'Erro': 'É necessária uma lista de bilhetes'}), 400

    for i, bilhete in enumerate(bilhetes):
        if not isinstance(bilhete, dict):
            return jsonify({'Erro': f'O bilhete #{i+1} não é um objeto válido'}), 400
        if 'nome' not in bilhete or 'prim_classe' not in bilhete:
            return jsonify({'Erro': f'Bilhete #{i+1} incompleto (requer "nome" e "prim_classe")'}), 400
        if not isinstance(bilhete['prim_classe'], bool):
            return jsonify({'Erro': f'Campo "prim_classe" deve ser true ou false no bilhete #{i+1}'}), 400
        nome = bilhete['nome'].strip()
        if not re.match(r"^[\w\sáéíóúàãõâêîôûç'-]{3,50}$", nome, re.IGNORECASE):
            return jsonify({'Erro': f'Nome inválido no bilhete #{i+1}'}), 400

    conn = None
    try:
        conn = pool.getconn()
        conn.autocommit = False

        with conn.cursor() as cur:
            # Criar nova venda
            cur.execute(
                """
                INSERT INTO venda (nif_cliente, balcao, hora)
                SELECT %(nif)s, v.partida, current_timestamp
                FROM voo v
                WHERE v.id = %(voo_id)s
                RETURNING codigo_reserva;
                """,
                {'nif': nif, 'voo_id': voo_id}
            )
            res = cur.fetchone()
            if res is None:
                conn.rollback()
                return jsonify({'Erro': 'Voo não encontrado'}), 404

            codigo_reserva = res[0]
            bilhetes_registados = []

            for bilhete in bilhetes:
                is_prim_classe = bilhete['prim_classe']

                # Buscar preço médio
                cur.execute(
                    """
                    SELECT ROUND(AVG(preco), 2)
                    FROM bilhete
                    WHERE voo_id = %(voo_id)s AND prim_classe = %(is_prim_classe)s;
                    """,
                    {'voo_id': voo_id, 'is_prim_classe': is_prim_classe}
                )
                row = cur.fetchone()
                if row is None or row[0] is None:
                    # preços iniciais default para o primeiro bilhete da classe
                    preco = 120.0 if is_prim_classe else 65.0
                else:
                    preco = float(row[0])


                # inserir bilhete com lugar disponível
                cur.execute(
                    """
                    INSERT INTO bilhete (
                        voo_id, codigo_reserva, nome_passegeiro, preco, prim_classe, lugar, no_serie)
                    SELECT
                        v.id,
                        %(codigo_reserva)s,
                        %(nome)s,
                        %(preco)s,
                        %(is_prim_classe)s,
                        a.lugar,
                        a.no_serie
                    FROM voo v
                    JOIN assento a ON a.no_serie = v.no_serie
                    WHERE v.id = %(voo_id)s AND a.prim_classe = %(is_prim_classe)s
                      AND NOT EXISTS (
                          SELECT 1 FROM bilhete b
                          WHERE b.voo_id = v.id AND b.lugar = a.lugar AND b.no_serie = a.no_serie
                      )
                    LIMIT 1
                    RETURNING lugar, no_serie;
                    """,
                    {
                        'codigo_reserva': codigo_reserva,
                        'nome': bilhete['nome'],
                        'preco': preco,
                        'is_prim_classe': is_prim_classe,
                        'voo_id': voo_id
                    }
                )
                bilhete_info = cur.fetchone()
                if bilhete_info is None:
                    conn.rollback()
                    return jsonify({'Erro': 'Sem lugares disponíveis na classe escolhida'}), 409   

                bilhetes_registados.append({
                    'nome': bilhete['nome'],
                    'prim_classe': is_prim_classe,
                    'lugar': bilhete_info[0],
                    'no_serie': bilhete_info[1],
                    'preco': preco
                })

        conn.commit()
        return jsonify({
            'Sucesso': 'Compra realizada com sucesso',
            'codigo_reserva': codigo_reserva,
            'bilhetes': bilhetes_registados
        }), 200

    except Exception as e:
        app.logger.error("Erro: %s : %s", type(e), e)
        if conn:
            conn.rollback()
        return jsonify({'Erro': 'Erro interno do servidor'}), 500

    finally:
        if conn:
            pool.putconn(conn)

@limiter.limit("1 per second")
@app.route("/checkin/<int:bilhete_id>/", methods=("POST",))
def realiza_checkin(bilhete_id):
    """
    Faz o check-in de um bilhete, atribuindo-lhe automaticamente 
    um assento da classe correspondente.
    """

    conn = None
    try:
        conn = pool.getconn()
        conn.autocommit = False

        with conn.cursor() as cur:
                # 1 vamos  verificar se o bilhete existe
                cur.execute("""
                    SELECT b.id, b.voo_id, b.prim_classe, b.lugar, v.no_serie, v.hora_partida
                    FROM bilhete b
                    JOIN voo v ON b.voo_id = v.id
                    WHERE b.id = %s
                """, (bilhete_id,))
                bilhete = cur.fetchone()

                if bilhete is None:
                    return jsonify({'Erro': 'Bilhete não encontrado'}), 404

                id_b, voo_id, prim_classe, lugar_atual, no_serie, hora_partida = bilhete

                # 2-  vamos verificar se já check-in feito
                if lugar_atual is not None:
                    return jsonify({'Erro': 'Check-in já realizado para este bilhete'}), 409

                # 3. Verificar se o voo já saiu
                cur.execute("SELECT hora_partida FROM voo WHERE id = %s", (voo_id,))
                hora = cur.fetchone()
                if hora and hora[0] <= datetime.now():
                    return jsonify({'Erro': 'Voo já partiu —- check-in não permitido'}), 409

                # 4- pprocurar assento livre da mesma classe
                cur.execute("""
                    SELECT a.lugar
                    FROM assento a
                    WHERE a.no_serie = %s
                      AND a.prim_classe = %s
                      AND NOT EXISTS (
                          SELECT 1 FROM bilhete b2
                          WHERE b2.voo_id = %s
                            AND b2.no_serie = a.no_serie
                            AND b2.lugar = a.lugar
                      )
                    LIMIT 1
                """, (no_serie, prim_classe, voo_id))
                assento = cur.fetchone()

                if assento is None:
                    return jsonify({'erro': 'Sem lugares disponíveis para a classe do bilhete'}), 409

                lugar_atribuido = assento[0]

                # 5. atribuir lugar
                cur.execute("""
                    UPDATE bilhete
                    SET lugar = %s
                    WHERE id = %s
                    RETURNING id
                """, (lugar_atribuido, bilhete_id))

        conn.commit()
        return jsonify({
                'Sucesso': 'Check-in realizado com sucesso',
                'lugar_atribuido': lugar_atribuido
        }), 200

    except Exception as e:
        app.logger.debug("Erro no check-in: %s : %s", type(e), e)
        if 'conn':
            conn.rollback()
        return jsonify({'Erro': 'Erro interno do servidor'}), 500
    finally:
        if conn:
            pool.putconn(conn)


@app.route("/ping", methods=("GET",))
@limiter.exempt
def ping():
    log.debug("ping!")
    return jsonify({"message": "pong!", "status": "success"})


if __name__ == "__main__":
    app.run(debug=True)


