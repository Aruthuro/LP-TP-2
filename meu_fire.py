#!/usr/bin/env python3
"""Implementação de mini-Fire."""

import sys
import inspect
import importlib.util
import re
from pathlib import Path


def carregar_modulo(caminho):
    caminho = Path(caminho)
    if not caminho.exists():
        caminho_str = str(caminho).replace("\\", "/")
        print(f"Erro: Arquivo '{caminho_str}' não encontrado")
        sys.exit(1)

    nome_modulo = caminho.stem
    spec = importlib.util.spec_from_file_location(nome_modulo, caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def extrair_docstring_func(func):
    doc = inspect.getdoc(func)
    if not doc:
        return "", {}

    lines = doc.strip().split("\n")
    descricao = lines[0].strip()

    params_doc = {}
    args_section = False
    for line in lines[1:]:
        stripped = line.strip()
        if stripped.lower().startswith("args:"):
            args_section = True
            continue
        if args_section:
            if stripped.lower().startswith(("returns:", "raises:")):
                args_section = False
                continue
            if ":" in stripped and not stripped.startswith(" "):
                continue
            match = re.match(r"^(\w+)\s*:\s*(.+)$", stripped)
            if match:
                params_doc[match.group(1)] = match.group(2).strip()

    return descricao, params_doc


def parsear_valor(valor_str, tipo_alvo, nome_param):
    try:
        if tipo_alvo is bool:
            if valor_str.lower() in ("true", "yes", "1"):
                return True
            elif valor_str.lower() in ("false", "no", "0"):
                return False
            else:
                raise ValueError
        elif tipo_alvo is int:
            return int(valor_str)
        elif tipo_alvo is float:
            return float(valor_str)
        elif tipo_alvo is str:
            return valor_str
        else:
            return valor_str
    except (ValueError, TypeError):
        tipo_nome = tipo_alvo.__name__ if tipo_alvo else "desconhecido"
        print(f"Erro: Parâmetro '{nome_param}' esperava {tipo_nome}, recebeu '{valor_str}'")
        sys.exit(1)


def nome_tipo(tipo):
    if tipo is None or tipo is inspect.Parameter.empty:
        return ""
    return tipo.__name__


def mostrar_ajuda_geral(modulo, funcoes):
    nome_arquivo = Path(modulo.__file__).name if hasattr(modulo, "__file__") else modulo.__name__
    print(f"Módulo: {nome_arquivo}")

    doc_modulo = inspect.getdoc(modulo)
    if doc_modulo:
        print(f"Descrição: {doc_modulo.split(chr(10))[0]}")
    print()

    print("Comandos disponíveis:")
    print()

    for nome, func in sorted(funcoes.items()):
        descricao, params_doc = extrair_docstring_func(func)
        sig = inspect.signature(func)
        print(f"  {nome}  - {descricao}")
        print(f"  Parâmetros:")
        for param_nome, param in sig.parameters.items():
            tipo = param.annotation if param.annotation is not inspect.Parameter.empty else None
            tipo_str = nome_tipo(tipo) if tipo else ""

            if param.default is inspect.Parameter.empty:
                obrig = "obrigatório"
            else:
                obrig = f"padrão={param.default}"

            doc_desc = params_doc.get(param_nome, "")
            if doc_desc:
                print(f"      --{param_nome} ({tipo_str}, {obrig}): {doc_desc}")
            else:
                print(f"      --{param_nome} ({tipo_str}, {obrig})")
        print()


def mostrar_ajuda_comando(nome_func, func):
    descricao, params_doc = extrair_docstring_func(func)
    sig = inspect.signature(func)

    print(f"Comando: {nome_func}")
    print(f"Descrição: {descricao}")
    print()

    uso = f"{nome_func}"
    for param_nome, param in sig.parameters.items():
        tipo = param.annotation if param.annotation is not inspect.Parameter.empty else None
        tipo_str = nome_tipo(tipo).upper() if tipo else "VAL"

        if param.default is inspect.Parameter.empty:
            uso += f" --{param_nome} {tipo_str}"
        elif tipo is bool:
            uso += f" [--{param_nome}]"
        else:
            uso += f" [--{param_nome} {tipo_str}]"

    print(f"Uso: {uso}")
    print()
    print("Parâmetros:")
    for param_nome, param in sig.parameters.items():
        tipo = param.annotation if param.annotation is not inspect.Parameter.empty else None
        tipo_str = nome_tipo(tipo) if tipo else ""

        if param.default is inspect.Parameter.empty:
            obrig = "obrigatório"
        else:
            obrig = f"padrão={param.default}"

        doc_desc = params_doc.get(param_nome, "")
        if doc_desc:
            print(f"  --{param_nome} ({tipo_str}, {obrig}): {doc_desc}")
        else:
            print(f"  --{param_nome} ({tipo_str}, {obrig})")
    print()

    if sig.return_annotation is not inspect.Parameter.empty and sig.return_annotation is not None:
        doc = inspect.getdoc(func) or ""
        if "Returns:" in doc:
            ret_texto = doc.split("Returns:")[-1].strip().split("\n")[0]
            print(f"Retorna: {ret_texto}")


def meu_fire(caminho_modulo):
    args = sys.argv[2:]

    modulo = carregar_modulo(caminho_modulo)

    funcoes = {}
    for nome, obj in inspect.getmembers(modulo, inspect.isfunction):
        if getattr(obj, "__module__", None) == modulo.__name__:
            funcoes[nome] = obj

    if not args or args[0] in ("--help", "-h", "ajuda"):
        mostrar_ajuda_geral(modulo, funcoes)
        return

    nome_comando = args[0]

    if nome_comando not in funcoes:
        print(f"Erro: Comando '{nome_comando}' não encontrado. Use --help para listar.")
        sys.exit(1)

    func = funcoes[nome_comando]
    resto_args = args[1:]

    if resto_args and resto_args[0] in ("--help", "-h"):
        mostrar_ajuda_comando(nome_comando, func)
        return

    sig = inspect.signature(func)
    params = list(sig.parameters.values())

    args_nomeados = {}
    args_posicionais = []
    i = 0
    while i < len(resto_args):
        arg = resto_args[i]
        if arg.startswith("--"):
            nome_param = arg[2:]
            if nome_param not in sig.parameters:
                print(f"Erro: Parâmetro desconhecido '--{nome_param}'")
                sys.exit(1)

            param_obj = sig.parameters[nome_param]
            tipo = param_obj.annotation if param_obj.annotation is not inspect.Parameter.empty else str

            if tipo is bool:
                if param_obj.default is True:
                    if i + 1 < len(resto_args) and resto_args[i + 1].lower() in ("false", "no", "0"):
                        args_nomeados[nome_param] = False
                        i += 2
                        continue
                    else:
                        args_nomeados[nome_param] = False
                        i += 1
                        continue
                else:
                    args_nomeados[nome_param] = True
                    i += 1
                    continue
            else:
                if i + 1 >= len(resto_args):
                    print(f"Erro: Parâmetro '--{nome_param}' requer um valor")
                    sys.exit(1)
                args_nomeados[nome_param] = parsear_valor(resto_args[i + 1], tipo, nome_param)
                i += 2
        else:
            args_posicionais.append(arg)
            i += 1

    remaining_required = []
    for param_obj in params:
        if param_obj.name not in args_nomeados and param_obj.default is inspect.Parameter.empty:
            remaining_required.append(param_obj)

    if len(args_posicionais) != len(remaining_required):
        print(f"Erro: Função '{nome_comando}' requer {len(remaining_required)} argumentos posicionais")
        sys.exit(1)

    kwargs = {}
    idx_pos = 0
    for param_obj in params:
        if param_obj.name in args_nomeados:
            kwargs[param_obj.name] = args_nomeados[param_obj.name]
        elif param_obj.default is inspect.Parameter.empty:
            tipo = param_obj.annotation if param_obj.annotation is not inspect.Parameter.empty else str
            kwargs[param_obj.name] = parsear_valor(args_posicionais[idx_pos], tipo, param_obj.name)
            idx_pos += 1
        else:
            kwargs[param_obj.name] = param_obj.default

    try:
        func(**kwargs)
    except Exception as e:
        print(f"Erro ao executar '{nome_comando}': {e}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python meu_fire.py <arquivo.py> [comando] [args...]")
        sys.exit(1)

    caminho = sys.argv[1]
    meu_fire(caminho)
