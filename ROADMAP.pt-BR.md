# Roadmap

🇺🇸 [English](ROADMAP.md)

Hoje o Proton reutiliza o navegador baseado em Chromium já instalado na máquina do usuário. Isso o mantém minúsculo
(sem motor embutido), mas também nos faz depender do navegador que existir. Esta página registra para onde queremos ir.
Ideias e PRs são bem-vindos — comente na issue do roadmap ou abra uma nova.

## Curto prazo

- Robustez em Linux/macOS: suporte a Wayland no controle da janela, testes de CI em desktop real.
- Ajudas de empacotamento (receita de PyInstaller) para distribuir um app Proton como executável único.
- API JavaScript (`proton.*`) tipada e documentada e mais helpers página → Python.

## Longo prazo: um "runtime Proton" (estilo Electron)

Objetivo: um runtime de janela próprio e autocontido, para que os apps não dependam de um navegador instalado e tenham
controle total (sem barra de URL por construção, menus próprios, ícone de bandeja, diálogos nativos, eventos de janela confiáveis).

Opções avaliadas:

| Opção | Vantagens | Desvantagens |
|---|---|---|
| **WebView do sistema** (WebView2 no Windows, WebKitGTK no Linux, WKWebView no macOS), como `pywebview`/Tauri | Minúsculo, nativo, sem download extra, API de janela real | Motores diferentes por SO, mais código por plataforma |
| **CEF** (Chromium Embedded Framework) via bindings Python | Mesmo motor em todo lugar, controle total | Grande (~100+ MB), manutenção dos bindings |
| **Chromium embutido + shell Node.js** (estilo Electron) | O mais poderoso, ecossistema Node | O maior; um shell em Node falando com o Python pelo mesmo protocolo WebSocket é viável |

Caminho sugerido:

1. Definir a **interface de backend de janela** (já iniciada com `Window` em `proton/window.py`) como contrato estável e documentado.
2. Adicionar um **backend WebView** experimental que substitui a abertura do navegador e o controle da janela, mantendo `main.js` e o protocolo.
3. Avaliar um **shell Node.js/Electron** como outro backend: abriria a mesma página `http://127.0.0.1:<porta>` e exporia recursos nativos (menus, bandeja, diálogos) por novas ações do protocolo.
4. Deixar o usuário escolher: `Proton(path, backend="browser" | "webview" | "electron")`.

Como o protocolo página ↔ Python já é independente do navegador, todos os backends podem reutilizá-lo.
