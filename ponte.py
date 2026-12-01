#!/usr/bin/env python3
"""Cliente da Ponte GPU: o Claude Code na nuvem usa o PC do usuário (RTX 2060) para render pesado.
Só biblioteca padrão. Precisa das variáveis PONTE_URL e PONTE_CHAVE (a chave NUNCA vai para o repositório).

  python ponte.py status                          # PC ligado? fila?
  python ponte.py arquivos                        # o que está na ponte (inclui o que o usuário mandou pelo celular)
  python ponte.py enviar foto1.jpg video.mp4      # sobe arquivos (partes de 8 MB, retoma se cair)
  python ponte.py tarefa video '{"fps":30}' video.mp4 --descricao "drone do retiro"
  python ponte.py script blender cena.py [arquivos...] --args 1080 1920 --timeout 120
  python ponte.py esperar <id>                    # acompanha até terminar (o PC liga sozinho se estiver desligado)
  python ponte.py baixar <id> [pasta]             # baixa os resultados da tarefa
  python ponte.py ligar                           # só liga o PC (sem tarefa)
  --- ponte 2.0 (30/11/2026) ---
  python ponte.py log <id>                        # log inteiro (ao vivo enquanto roda)
  python ponte.py cancelar <id>                   # cancela; se estiver rodando, o PC mata o processo em ~15 s
  python ponte.py repetir <id>                    # copia a tarefa para o fim da fila (depois de erro/cancelamento)
  python ponte.py fila limpar | pausar | retomar  # cancela o que está na fila / segura a fila / solta
  python ponte.py novidades [ok]                  # o que mudou na ponte (ok = marcar como lidas)
  python ponte.py ajuda                           # manual atual da ponte (GET /ajuda)
Scripts: imprima "PROGRESSO: 42" (flush=True) para a barra andar; o log sobe a cada ~20 s.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

URL = os.environ.get("PONTE_URL", "https://ponte-gpu-production.up.railway.app").rstrip("/")
CHAVE = os.environ.get("PONTE_CHAVE", "")
PARTE = 8 * 1024 * 1024


def req(metodo, caminho, corpo=None, cab=None, timeout=120):
    if not CHAVE:
        sys.exit("Defina PONTE_CHAVE (variável de ambiente do ambiente da nuvem).")
    h = {"x-chave": CHAVE, **(cab or {})}
    if isinstance(corpo, (dict, list)):
        corpo = json.dumps(corpo).encode()
        h["Content-Type"] = "application/json"
    r = urllib.request.Request(URL + caminho, data=corpo, method=metodo, headers=h)
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        b = resp.read()
        return json.loads(b) if resp.headers.get("Content-Type", "").startswith("application/json") else b


def enviar(caminho):
    nome = os.path.basename(caminho)
    tam, off = os.path.getsize(caminho), 0
    with open(caminho, "rb") as f:
        while off < tam or (tam == 0 and off == 0):
            f.seek(off)
            try:
                off = req("PUT", f"/arquivos/{urllib.parse.quote(nome)}?offset={off}", f.read(PARTE),
                          {"Content-Type": "application/octet-stream"}, timeout=600)["bytes"]
                print(f"  {nome}: {off * 100 // max(tam, 1)}%", end="\r")
                if tam == 0:
                    break
            except urllib.error.HTTPError as e:
                if e.code != 409:
                    raise
                off = json.loads(e.read())["tamanhoAtual"]
            except OSError as e:
                print(f"\n  rede: {e}; tentando de novo")
                time.sleep(5)
    print(f"  {nome}: enviado ({tam / 1048576:.1f} MB)")
    return nome


def baixar(nome, pasta="."):
    os.makedirs(pasta, exist_ok=True)
    destino = os.path.join(pasta, nome)
    for _ in range(20):
        feito = os.path.getsize(destino) if os.path.exists(destino) else 0
        try:
            r = urllib.request.Request(URL + "/arquivos/" + urllib.parse.quote(nome),
                                       headers={"x-chave": CHAVE, **({"Range": f"bytes={feito}-"} if feito else {})})
            with urllib.request.urlopen(r, timeout=600) as resp, open(destino, "ab" if feito and resp.status == 206 else "wb") as f:
                while True:
                    b = resp.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            print(f"  baixado: {destino}")
            return destino
        except urllib.error.HTTPError as e:
            if e.code == 416:
                return destino
            raise
        except OSError as e:
            print(f"  rede: {e}; retomando")
            time.sleep(5)
    sys.exit(f"não consegui baixar {nome}")


def tarefa(tipo, params, arquivos, descricao=""):
    nomes = [enviar(a) if os.path.exists(a) else a for a in arquivos]  # nome que já está na ponte também vale
    j = req("POST", "/tarefas", {"tipo": tipo, "params": params, "arquivos": nomes, "descricao": descricao})
    print(f"tarefa {j['id']} criada · PC {'ligado' if j.get('pcLigado') else 'desligado: o tablet liga em até ~2 min'}")
    return j["id"]


def esperar(tid, max_min=240):
    ultimo = None
    fim = time.time() + max_min * 60
    while time.time() < fim:
        t = req("GET", f"/tarefas/{tid}")
        linha = f"{t['estado']} {t.get('progresso', 0)}%"
        if linha != ultimo:
            print(time.strftime("%H:%M:%S"), linha, (t.get("log") or [""])[-1][:120])
            ultimo = linha
        if t["estado"] in ("feita", "erro", "cancelada"):
            if t.get("erro"):
                print("ERRO:", t["erro"])
            return t
        time.sleep(10)
    sys.exit("tempo esgotado esperando a tarefa")


def opcao(args, nome, n=1):
    """--opcao valor (n=1) ou --opcao a b c ... até o fim (n=-1); remove da lista."""
    if nome not in args:
        return None
    i = args.index(nome)
    if n == -1:
        v = args[i + 1:]
        del args[i:]
    else:
        v = args[i + 1]
        del args[i:i + 2]
    return v


if __name__ == "__main__":
    a = sys.argv[1:]
    cmd = a.pop(0) if a else "status"
    if cmd == "status":
        print(json.dumps(req("GET", "/pc"), ensure_ascii=False, indent=2))
    elif cmd == "arquivos":
        for x in req("GET", "/arquivos"):
            print(f"{x['bytes'] / 1048576:8.1f} MB  {x['nome']}")
    elif cmd == "enviar":
        for f in a:
            enviar(f)
    elif cmd == "tarefa":
        desc = opcao(a, "--descricao") or ""
        tipo, params = a[0], json.loads(a[1] if len(a) > 1 else "{}")
        print(tarefa(tipo, params, a[2:], desc))
    elif cmd == "script":
        desc = opcao(a, "--descricao") or "script"
        tmin = opcao(a, "--timeout")
        sargs = opcao(a, "--args", -1) or []
        ling, arq = a[0], a[1]
        params = {"linguagem": ling, "codigo": open(arq, encoding="utf-8").read(), "args": sargs}
        if tmin:
            params["timeout_min"] = int(tmin)
        print(tarefa("script", params, a[2:], desc))
    elif cmd == "esperar":
        esperar(a[0])
    elif cmd == "baixar":
        t = req("GET", f"/tarefas/{a[0]}")
        for n in t.get("resultados", []):
            baixar(n, a[1] if len(a) > 1 else ".")
    elif cmd == "ligar":
        req("POST", "/ligar")
        print("pedido enviado: o tablet liga o PC em até ~2 min")
    elif cmd == "log":
        r = req("GET", f"/tarefas/{a[0]}/log")
        print(r.decode("utf-8", "replace") if isinstance(r, bytes) else json.dumps(r, ensure_ascii=False, indent=2))
    elif cmd == "cancelar":
        print(req("POST", f"/tarefas/{a[0]}/cancelar").get("estado"))
    elif cmd == "repetir":
        print(json.dumps(req("POST", f"/tarefas/{a[0]}/repetir"), ensure_ascii=False))
    elif cmd == "fila":
        acao = a[0] if a else ""
        if acao == "limpar":
            print(json.dumps(req("POST", "/fila/limpar"), ensure_ascii=False))
        elif acao in ("pausar", "retomar"):
            print(json.dumps(req("POST", "/fila/pausar", {"pausada": acao == "pausar"}), ensure_ascii=False))
        else:
            sys.exit("uso: ponte.py fila limpar | pausar | retomar")
    elif cmd == "novidades":
        if a and a[0] == "ok":
            print(json.dumps(req("POST", "/novidades/ok"), ensure_ascii=False))
        else:
            d = req("GET", "/novidades")
            print(d.get("versao"))
            for n in d.get("novidades", []):
                print("-", n)
    elif cmd == "ajuda":
        r = req("GET", "/ajuda")
        print(r.decode("utf-8", "replace") if isinstance(r, bytes) else r)
    else:
        print(__doc__)
