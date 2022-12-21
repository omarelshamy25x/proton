#####   NOME:              main.py
#####   VERSÃO:            1.0.0
#####   DESCRIÇÃO:         Codigo que vai usar a INTERFACE
#####   DATA DA CRIAÇÃO:   12/12/2022
#####   ÚLTIMA MOD.:       16/12/2022
#####   ESCRITO POR:       Osmar Jr

from proton import *
# from time import sleep


class Gui:
    # INICIA INTERFACE
    def __init__(self):
        path = f'{os.getcwd()}/src/login.html'
        self.proton = Proton(path)
        self.proton.init_size = 320,400
        self.proton.init_position = randint(100,200),randint(0,300)
        self.proton.hide_cmd = False
        # funcao a ser chamada quando a INTERFACE enviar um action 'login' os arg é o JSON
        self.proton.signal('login', self.login)

        # INICIA O NAVEGADOR E SERVIDOR WEBSOCKET
        # INICIA O CODIGO DO PROGRAMA EM UMA THREAD (self.inciia)
        # LOOP PRINCIPAL (AQUI TRAVA O CODIGO, RODA PELA THREAD)
        self.proton.start(self.inicia)
        print('**** encerra.....')

    # CODIGO DO PROGRAMA
    # roda na thread
    def inicia(self):
        # sleep(2)
        # redimensiona janela
        # self.proton.resize(320,400)  #230,330
        # muda titulo
        # self.proton.setTitle('Teste ok')  # tava bugando na hora de achar a janela com pyautogui
        # sleep(1)
        # self.proton.janela.maximize()
        self.proton.setTextById('texto2', 'mudando ID...')

        sleep(1)
        # pega texto no id 'texto1'
        # from datetime import datetime
        # t0 = datetime.timestamp(datetime.now())
        text = self.proton.getTextById('texto1')
        # t1 = datetime.timestamp(datetime.now())
        # print(t1-t0, t1,t0,"TEMPO DE RESPOSTA\n")
        # 0.064 Segundos > 40ms
        print("TEXTO>>>>", text)
        # self.proton.location('https://example.com')

        text = self.proton.getValueById('usuario')
        print("VALUE>>>>", text)

        self.proton.setValueById('senha', 'SENHA')
        self.proton.setValueById('senha', 'SENHA2')

        text = self.proton.getValueById('cars')
        print("VALUE>>>>", text)
        # sleep(2)
        self.proton.setValueById('cars', 'mercedes')

        text = self.proton.isCheckedId('scales')
        print("VALUE>>>>", text)

        self.proton.checkId(True, 'horns')
        self.proton.checkId(False, 'scales')

        text = self.proton.getFormData('form')
        print("VALUE>>>>", text)

        text = self.proton.getObject('senha', 'placeholder')
        print("VALUE>>>>", text)

        self.proton.setObject('senha', 'SENHA...', 'placeholder')

        # self.proton.send_signal({'action':'cmd', 'cmd': 'document.getRootNode().documentElement.innerHTML = "Desconectado...";'})
        #
        # sleep(2)

        path = f'{os.getcwd()}/src/login_bak.html'
        self.proton.newPage(path)

        # self.proton.setTextById('texto2', 'LOGADO COM SUCESSO')


    # função chamada pela interface
    def login(self, data):
        print('ok', data)
        # define texto no id 'texto1'
        self.proton.setTextById('texto1', 'Logado em '+data['user'])

if __name__ == '__main__':
    gui = Gui()
