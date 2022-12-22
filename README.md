# proton
Interface Python utilizando o navegador e HTML


DICAS PARA O HTML / JS

* Deixar tudo inline
* Definir o tamanho: <html height="400" width="300">
* Usar type="button" nos formularios
* Usar ID para identificar os elementos a serem utilizados (Set/Get)
* Nunca usar href na tag "a"
* Não usar as palavras reservadas do JS
* Funções reservadas: send, processa, encerra, getFormData


# >>> Exemplo de como utilizar
class Gui:
    # INICIA INTERFACE
    def __init__(self):
        path = f'{os.getcwd()}/src/login.html'
        self.proton = Proton(path)
        self.proton.init_size = 250, 400
        self.proton.hide_cmd = False
        self.proton.signal('login', self.login)
        self.proton.start(self.inicia, 'texto', 'texto2')

    def inicia(self, texto, texto2):
        print("CODIDO DO PROGRAMA")
        self.proton.resize(320,400)
        self.proton.setTitle('Teste ok') # muda titulo
        self.proton.janela.maximize()
        # coloca o texto no id 'id1'
        self.proton.setTextById('id', 'mudando ID...')
        # pega texto no elemento id 'id2'
        text = self.proton.getTextById('id2')
        print("TEXTO", text)
        abre nova pagina
        path = f'{os.getcwd()}/src/login_bak.html'
        self.proton.newPage(path)

