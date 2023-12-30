# NOME:              proton.py
# VERSÃO:            1.0.0
# DESCRIÇÃO:         INTERFACE UTILIZANDO HTML + CHOMIUM
# DATA DA CRIAÇÃO:   12/12/2022
# ÚLTIMA MOD.:       22/12/2022
# ESCRITO POR:       Osmar Jr

# TODO LIST:
'''
formSubmit (reconhecer botão, ao clicar, retornar JSON com dados do form)
setFormData (mandar JSON do PY pro JS para aplicar as configuração)

Mandar Position/Size na URL
Size no HTML para aplicar ao abrir
MELHORAR MUDANÇA DE PÁGINAS

Colocar servidor HTTP ao inves de arquivo

CONSUMO MEDIO: python (26-31MB), JANELA (10MB)
'''

import os
import pyautogui
import _thread as th
import asyncio
import websockets
import json
import subprocess
from random import randint
from time import sleep


class Proton():
    def __init__(self, path):
        self.active = None
        self.path = path
        self.socket = None
        self.init_size = 400, 560
        self.init_position = 0, 0
        self.message_s = []
        # self.message_r = []
        self.janela = None
        self.hide_cmd = True
        self.signals = {}
        self.response_by_id = {}
        self.change_window = False

        # sinal da interface (PADROES)
        self.signal('success', self.newPageOpenned)
        self.signal('listen_textById', self.listen_textById)

    #################
    # FUNÇÕES INTERNAS
    #################

    def inicia(self):
        # LOOP PRINCIPAL

        print('start')
        if self.hide_cmd:
            __import__('ctypes').WinDLL('user32').ShowWindow(
                __import__('ctypes').WinDLL('kernel32').GetConsoleWindow(), 0)

        th.start_new_thread(self.inicia_socket, tuple())
        th.start_new_thread(self.aguarda_mensagem, tuple())

        # define o endereço
        self.host = '127.1.1.1'
        # self.port = randint(10000, 20000)  # escolhe a porta aleatoriamente
        self.port = self.free_port()  # 1ms
        # adiciona o script ao HTML
        # TODO: COLOCAR NO TEMP E DELETAR JUNTO COM O HTML
        script = '<script src="./main.js" type="text/javascript"></script>'

        # dura 3ms para manipular
        # TODO: estudar a transmissão via HTTP ao inves de arquivo
        if os.path.exists(self.path):
            with open(self.path, 'r') as f:
                html = f.read()
            # self.path_ = self.path+str(randint(1,1000))+'.html'
            self.path_ = self.path+str(randint(999, 10000))+'.html'
            print(self.path_, 'PATH\n')
            with open(self.path_, 'w') as g:
                g.write(html+script)
        else:
            self.active = False
            raise Exception('Sem arquivo HTML')

        # TODO: colocar senha de verificação
        url = f'{self.path_}?url={self.host}:{self.port}'
        print('abre navegador\n')

        self.abre_navegador(url)  # 5ms
        print('fim navegador\n')

        self.get_window()
        print('fim window\n')

        # sleep(2)
        # PS: TAVA BUGANDO AQUI
        # os.remove(self.path_)

        print('janela\n')
        th.start_new_thread(self.wait_window_action, tuple())
        print('fim janela')

        # TODO: testar se esse while é relevante
        # while self.active is True:
        #     sleep(1)
    
    @staticmethod
    def free_port():
        # Escolhe uma porta livre para iniciar
        import socket
        free_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        free_socket.bind(('0.0.0.0', 0))
        free_socket.listen(5)
        port = free_socket.getsockname()[1]
        free_socket.close()
        return port

    # COLOCA A JANELA ABERTA EM self.janela
    # Todos os comandos da pyautogui poderao ser executados sobre ela
    # 'activate', 'area', 'bottom', 'bottomleft', 'bottomright', 'box', 'center', 'centerx', 'centery', 'close', 'height', 'hide', 'isActive', 'isMaximized', 'isMinimized', 'left', 'maximize', 'midbottom', 'midleft', 'midright', 'midtop', 'minimize', 'move', 'moveRel', 'moveTo', 'resize', 'resizeRel', 'resizeTo', 'restore', 'right', 'show', 'size', 'title', 'top', 'topleft', 'topright', 'visible', 'width'
    def get_window(self):

        # TODO: controlar janelas com o javascript
        # comando 'window'
        titulo = f'aba_{self.port}'
        self.setTitle(titulo, 'find')

        for test_w in range(1000):
            sleep(0.001)
            # demorando 1.3s (Ver como reduzir) >>>
            # demorando 60ms agora
            janelas = pyautogui.getWindowsWithTitle(titulo)
            if janelas:
                break

        if janelas:

            self.setTitle('titulo', 'find')

            self.active = True
            self.janela = janelas[0]
            # self.resize(*self.init_size)
            # self.janela.maximize()
            self.janela.activate()
            # print(dir(self.janela))
            print("JANELA ATIVA", test_w)

        else:
            print("janela não encontrada")
            self.active = False
            # input()

    def processa(self, data):
        try:
            dados = json.loads(data)
        except:
            print("NAO é JSON")
            return

        print(dados)
        # self.message_r.append(dados)

        if 'action' not in dados:
            print('sem acao')
            return

        action = dados['action']

        if action in self.signals:
            # pega funcao correspondente ao emit
            f = self.signals[action]
            print('executando emit', f)
            # executa funcao (De preferencia VOID)
            # verificar se essa função recebe parametros
            f(dados)

        else:
            print(f'emit {action} não inciado')

    # COLOCA A FUNÇÃO A SER EXECUTADA AO RECEBER UM COMANDO
    # (função void, já que nao vai retornar nada)
    # TODO: colocar tambem o numero de parametros
    def signal(self, action, function):
        print('EMIT>>>')
        print(function)
        if callable(function) is True:
            self.signals[action] = function
            print('SIGNALS', self.signals)
        else:
            print('Not callable')

    def inicia_socket(self):
        # trava o codigo aqui, por isso deve ter em thread
        asyncio.run(self.wait_connection())

    def aguarda_mensagem(self):
        # trava
        asyncio.run(self.__send())

    # ATUALMENTE APENAS VERIFICA SE FECHOU
    #  muda o self.active pata False
    def wait_window_action(self):
        print("\n\n>>> WAIT...\n\n")
        while 1:
            if self.socket and str(self.socket.state) == 'State.CLOSED':  # State.CLOSED
                # nao fecha o script caso esteja trocando a URL
                if self.change_window:
                    self.count += 1
                    if self.count <= 4:
                        print('aguarda nova pagina')
                        sleep(0.5)
                        continue

                self.active = False
                print(">>>FECHANDO\n\n")
                break
            else:
                self.count = 0
            # try:
            #     self.janela.size
            # except:
            #     print('fechou')
            #     self.active = False
            #     break

            sleep(0.05)

    # FUNÇÃO SINCRONA QUE ENVIA O SINAL PARA A JANELA
    # TODO: remover while daqui e deixar o if self.socket na funcao __send (FEITO)
    def send_signal(self, data):
        self.message_s.append(json.dumps(data))

        # # descontinuada
        # message = json.dumps(data)
        # while 1:
        #     # agurarda abrir a conexao (quando colocar na list pode tirar)
        #     # verifica o OPEN
        #     if self.socket:
        #         self.message_s.append(message)
        #         break
        #     else:
        #         sleep(0.001)

    # RECEBE MENSAGEM SOCKET DA JANELA
    async def echo(self, websocket, client):
        # aceita apenas uma conexao
        if self.socket and str(self.socket.state) == 'State.OPEN':  # State.CLOSED
            await websocket.close()
            print('já conectado')
            return False

        self.socket = websocket
        print("<<<< SOCKET CONECTADO >>>>")
        async for message in websocket:
            # print(message,websocket, client)
            self.processa(message)

    # ENVIA MENSAGEM SOCKET PARA A JANELA
    async def __send(self):
        while 1:
            # agurarda len(message_s) > 0 e o servidor estar aberto
            if self.message_s and self.socket and str(self.socket.state) == 'State.OPEN':
                print(self.message_s)
                await self.socket.send(self.message_s[0])
                del self.message_s[0]
            sleep(0.001)

    # AGUARDA O NAVEGADOR SE CONECTAR
    async def wait_connection(self):
        async with websockets.serve(self.echo, self.host, self.port):
            await asyncio.Future()  # run forever

        print('fim conn')

    # INICIA NAVEGADOR (CHROMIUM)
    def abre_navegador(self, url):
        # PATH BROWSER
        path_sys = os.environ
        find_browser = False
        # "C:\Program Files\Mozilla Firefox\firefox.exe" -kiosk -private-window https://example.com
        location = {
            'next': "\\Example\\Brave",
            
            "msedge": "\\Microsoft\\Edge\\Application",
            'chrome': "\\Google\\Chrome\\Application",
            'chromium': "\\Chromium\\Application",
            'brave': "\\BraveSoftware\\Brave-Browser\\Application",
            "CCleanerBrowser": "\\CCleaner Browser\\Application",
            # "firefox": "\\Mozilla Firefox",
            # 'next': "\\Example\\Brave",
        }

        x86 = ' (x86)'
        path = [path_sys['PROGRAMFILES'].replace(x86, '')+x86,  # garante que tenha o x86
                path_sys["PROGRAMFILES"].replace(
                    x86, ''),  # garante que não tenha o x86
                path_sys['LOCALAPPDATA']]

        # print(path)

        for navegador in list(location.keys()):
            for path_atual in path:
                path_browser = path_atual + location[navegador]

                if os.path.exists(path_browser):
                    path_browser = f"{path_browser}\\{navegador}.exe"
                    find_browser = True
                    break
            if find_browser:
                break

        if not find_browser:
            # TODO: INSTALAR UM NAVEGADOR
            print("Houve um erro")
            self.active = False
            raise Exception('Base para a interface não encontrada')

        print(path_browser)

        # temp_path = f'{path_sys[ "TEMP"]}\\proton_gui_data_{self.port}'
        # temp_path = f'{os.getcwd()}\\proton_gui_data_{self.port}'
        # temp_path = f'{os.getcwd()}\\proton_gui_data'
        temp_path = f'{path_sys["TEMP"]}\\proton_gui_data'

        arguments = f' --window-size={self.init_size[0]},{self.init_size[1]} --window-position={self.init_position[0]},{self.init_position[1]}'
        arguments += f' --user-data-dir={temp_path}'
        arguments += f' --allow-file-access-from-files --incognito --as-browser --force-app-mode1 --disable-extensions'

        # arguments += ' --start-fullscreen'

        # arguments = [

        #     f'window-size={self.init_size[0]},{self.init_size[1]}',
        #     f'window-position={self.init_position[0]},{self.init_position[1]}',
        #     f'user-data-dir={temp_path}',
        #     'allow-file-access-from-files','incognito','as-browser','force-app-mode1','disable-extensions',

        # ]

        # PS
        # arguments += f' --disk-cache-dir={temp_path}'+str(self.port) # nao resolveu

        # Colocando o user-data-dir consegui resolveu o problema de nao abrir ja no tamanho certo
        # só que deve gerar uma pasta para cada nova configuração
        # PS: não da certo usar user-data pois gera muito lixo (12-20MB por janela)

        cmd = f'"{path_browser}" {arguments} --app="{url}"'
        print(cmd)
        print("iniciando subprocess")
        subprocess.Popen(cmd)

    # LOOP FORA DA THREAD PARA MANTER O PROGRAMA ABERTO
    # Vai travar o codigo. Tudo o que for rodar, tem que iniciar
    #   na thread antes daqui.
    def wait(self):
        while self.active is not False:
            try:
                sleep(0.5)
            except KeyboardInterrupt:
                print("exit")
                if self.active is True:
                    self.active = False
                    self.janela.close()
                break
        print('fechou ... Proton->wait')

    # espera uma resposta da interface (SINCRONA)
    def wait_response(self, id):
        print("P>wait_response")
        # aguarda resposta (Timeout 2s)
        self.timeout = 2
        for n in range(self.timeout*100):
            if id in self.response_by_id:
                text = self.response_by_id[id]
                del self.response_by_id[id]
                print("RECEBEU", text)
                return text
            sleep(0.01)

    # aqui vai receber o valor do NAVEGADOR e mandar para a função 'wait_response'
    def listen_textById(self, data):  # sobe
        print('F>listen_textById')
        self.response_by_id[data['id']] = data['text']
        print(self.response_by_id)

    # envia self.thread(self.func, arg1, arg2)
    def thread(self, *args):
        args = list(args)
        func = args[0]

        args = tuple(args[1:])
        if (args):
            th.start_new_thread(func, args)
        else:
            th.start_new_thread(func, tuple())

    # ao receber SUCCESS
    def newPageOpenned(self, dados):
        print('interface aberta')
        self.change_window = False
        os.remove(self.path_)

    # **********************
    # FUNÇÕES FINAIS *******
    # **********************

    # TODO TESTAR DEIXAR A INTERFACE NA THREAD E A FUNCAO NORMAL
    # Inicia o websocketServer, abre o navegador e inica a função externa

    def start(self, *args):
        # inicia codigo da interface
        th.start_new_thread(self.inicia, tuple())

        # incia o processo princial (externo)
        self.thread(*args)
        self.wait()  # trava

    # ==> SOCKET

    # GET DATA (recebe resposta)

    # Recebe dados do formulario

    def getFormData(self, id):
        # TODO: colocar na getByID
        # Colocar para ja chamar a função ao "submeter" o formulario
        print('F>getFormData')
        return self.getById(id, 'getFormData')

    # input text / select (el.value)
    def getValueById(self, id):
        print('F>getValueById')
        return self.getById(id, 'getValueById')

    # el.[object]
    def getObject(self, id, obj):
        # self.signal('listen_textById', self.listen_textById)
        data = {'action': 'getById', 'id': id, 'type': 'getObject', 'obj': obj}
        self.send_signal(data)
        return self.wait_response(id)

    # el.innerHTML
    def getTextById(self, id):
        print('F>getTextById')
        return self.getById(id, 'getTextById')

    # radio e select
    # TODO: há duas formas de fazer>
    #  1 - verificar o 'name', e retornar os "True"
    #  2 - verificar 1 por 1

    # modo 2
    # f = new FormData(document.getElementById("form-email"));
    # for (const [key, value] of f) { console.log( `${key}: ${value}\n`); }

    def isCheckedId(self, id):  # modo 1
        return self.getById(id, 'isCheckedId')

        # checkbox >
        # el.checked
        # el.checked = true
        # el.checked = false

        # RADIO >
        # varrer o name e pegar o "checked"

    def getById(self, id, tipo):

        data = {'action': 'getById', 'id': id, 'type': tipo}
        print("JSON", data)
        self.send_signal(data)

        # aguarda resposta
        return self.wait_response(id)

    # GET RADIO BY NAME
    def getRadioChecked(self, name):
        data = {'action': 'getRadioChecked', 'name': name}
        self.send_signal(data)
        return self.wait_response(name)

    # SET DATA

    def checkId(self, text, id):
        self.setById(id, text, 'checkId')

    # text/div/outros (innerHTML) >>>
    # define texto em um id da interface
    def setTextById(self, id, text):
        # data = {'action':'setTextById', 'text':text,'id': id}
        # self.send_signal(data)
        self.setById(id, text, 'setTextById')

    def setValueById(self, id, text):
        self.setById(id, text, 'setValueById')

    def setObject(self, id, text, obj):
        data = {'action': 'setById', 'text': text,
                'id': id, 'type': 'setObject', 'obj': obj}
        self.send_signal(data)

    def setById(self, id, text, tipo):
        data = {'action': 'setById', 'text': text, 'id': id, 'type': tipo}
        self.send_signal(data)

    # SET RADIO BY NAME
    def setRadioChecked(self, name, value):
        data = {'action': 'setRadioChecked', 'name': name, 'value': value}
        self.send_signal(data)

    # ==> JANELA

    # titulo da janela

    def setTitle(self, titulo, find=None):
        data = {'action': 'title', 'title': titulo}
        if find:
            data[find] = 1
        self.send_signal(data)

    def resize(self, *size):
        self.janela.resizeTo(*size)

    # abre outro HTML (vai desconectar o socket)
    def location(self, url):
        data = {'action': 'url', 'url': url}
        self.send_signal(data)

    # USANDO innerHTML (NAO APLICA JS)
    def newPageStatic(self, path):
        # TODO: comparar com o location.href
        if os.path.exists(path):
            script = '<script src="./main.js" type="text/javascript"></script>'

            f = open(path, 'r')
            html_ = f.read()
            f.close()

            # html_ += script
            self.send_signal({'action': 'newPage', 'page': html_})
        else:
            print('nao encontrado')

    # PS: apos fazer isso o window.close() nao funciona mais
    # testar window.open() ao inves de href
    def newPage(self, path):
        if os.path.exists(path):

            self.change_window = True

            script = '<script src="./main.js" type="text/javascript"></script>'

            with open(path, 'r') as f:
                html = f.read()
            path_ = path+str(randint(1, 1000))+'.html'
            with open(path_, 'w') as g:
                g.write(html+script)

            self.path_ = path_.replace('\\', '/')
            print(self.path_, 'PATH\n')
            # self.send_signal({'action':'cmd', 'cmd': f'location.href = "{self.path_}?url={self.host}:{self.port}";'})
            self.location(f"{self.path_}?url={self.host}:{self.port}")

        else:
            print('nao encontrado')


# >>> Exemplo de como utilizar
# class Gui:
#     # INICIA INTERFACE
#     def __init__(self):
#         path = f'{os.getcwd()}/src/login.html'
#         self.proton = Proton(path)
#         self.proton.init_size = 250, 400
#         self.proton.hide_cmd = False
#         self.proton.signal('login', self.login)
#         self.proton.start(self.inicia, 'texto', 'texto2')
#
#     def inicia(self, texto, texto2):
#         print("CODIDO DO PROGRAMA")
#         self.proton.resize(320,400)
#         self.proton.setTitle('Teste ok') # muda titulo
#         self.proton.janela.maximize()
#         # coloca o texto no id 'id1'
#         self.proton.setTextById('id', 'mudando ID...')
#         # pega texto no elemento id 'id2'
#         text = self.proton.getTextById('id2')
#         print("TEXTO", text)
          # abre nova pagina
#         path = f'{os.getcwd()}/src/login_bak.html'
#         self.proton.newPage(path)


# import os,_thread;
# for n in range(15):__import__('time').sleep(2);_thread.start_new_thread(os.system, ('start python main.py',))
