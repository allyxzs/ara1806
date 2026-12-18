# ARA 1806 · Walking Route Planner

[English](README.md) · **Português** · [Español](README.es.md)

![ARA 1806 Walking Route Planner demo](assets/demo.gif)

<img src="assets/logo.svg" alt="ARA 1806 logo" width="96" align="left">

**Uma rota contada em pegadas: sombra, iluminação, calçadas e paradas pontuadas trecho a trecho.**

<br clear="left">

![ARA 1806 page](assets/print.png)

## O que faz

- **Rota trecho a trecho** — descreva cada pedaço (distância, sombra, iluminação, calçada, inclinação, parada) e receba o tempo de caminhada ajustado pelas subidas.
- **Pontuações de sombra e segurança** — sombra ponderada pela distância e índice de segurança de iluminação, calçadas e sombra, além da nota geral da rota.
- **Alertas de distância sem parada** — sinaliza trechos longos sem banco, pouca sombra, subidas íngremes, trechos escuros e falta de calçada antes de sair.
- **Página de pegadas trilíngue** — interface completa em inglês, português e espanhol, com a escolha salva nesta máquina.

## Demo

Demo determinística offline (dados fictícios fixos). Rode com:

```sh
./bin/ara1806 demo
```

```text
ARA 1806 Walking Route Planner — demo (5 segments)
Elm Street          600 m    7.7 min  shade 70%
Market Square       450 m    5.6 min  shade 35%
Riverside Path     1100 m   14.6 min  shade 85%
Hill Steps          380 m    6.5 min  shade 55%
Old Town Lane       520 m    7.1 min  shade 60%
total 3.05 km in 42 min, shade 67%, safety 74, route score 64
warnings: long_no_rest, steep, no_sidewalk
```

Gráfico gerado pela própria ferramenta (comando `grafico`, determinístico byte a byte):

![ARA 1806 chart](assets/grafico.svg)

## Como rodar

Zero dependências — só a biblioteca padrão de Python. A página serve apenas em `127.0.0.1:18060`:

```sh
./bin/ara1806 serve   # http://127.0.0.1:18060
```

CLI: `demo`, `plan exemplo/route.json`, `grafico [caminho]`, `serve`, `--version`. A `demo` aceita `--lang en|pt|es` no cabeçalho.

## API

`GET /api/health` → JSON de saúde · `GET /api/demo` → resultado da demo · `POST /api/plan` com corpo JSON como `exemplo/route.json` → JSON de resultado.

## Testes

```sh
make check
```

Os testes cobrem a matemática do domínio, a API HTTP e os três idiomas (mesmo conjunto de chaves i18n em EN/PT/ES, seletor de idioma, três READMEs linkados).

## Privacidade

Tudo roda na sua máquina. Sem conta, sem telemetria, sem rede externa, sem CDN. A única preferência salva é o idioma, no localStorage do navegador.

## Limites honestos

Limites honestos: as pontuações vêm só dos trechos que você descreve — este planejador não tem mapa, nem condições ao vivo, e não pode julgar se uma rua é realmente segura. Trate os alertas como convites para conferir a rota você mesmo, principalmente à noite.

## Licença

MIT © 2026 allyxzs. Veja [LICENSE](LICENSE).
