/*##### NOME:              main.js
#####   VERSÃO:            1.0.0
#####   DESCRIÇÃO:         Codigo que rodará Local-side no navegador para realizar a comunicação
#####   DATA DA CRIAÇÃO:   12/12/2022
#####   ÚLTIMA MOD.:       22/12/2022
#####   ESCRITO POR:       Osmar Jr
*/
// url = document.currentScript.getAttribute('url');

// pega parametros GET da URL
var urlAtual = window.location.href;
var urlClass = new URL(urlAtual);
var url = urlClass.searchParams.get("url");

console.log(url);

// redimensiona janela
var root = document.getRootNode().documentElement;

if (root.getAttribute('width') != null && root.getAttribute('height') != null) {
  console.log("REDIMENSIONA");
  window.resizeTo(root.getAttribute('width'), root.getAttribute('height'));

  // impede que movam a janela
  window.addEventListener("resize", function () {
    window.resizeTo(root.getAttribute('width'), root.getAttribute('height'));
  });

}

// conecta no WebSocket
try {
  socket = new WebSocket('ws://' + url);
} catch (e) {
  console.log(e);
  encerra();
}

// servidor aberto
socket.addEventListener('open', (event) => {
  // TODO: colocar chave de verificação
  // socket.send('Hello Server!');
  send('{"action":"success", "status":1}');
});

// mensagem recebida
socket.addEventListener('message', (event) => {
  console.log('Message from server ', event.data);
  processa(event.data);
});

// caso a conexao socket feche
socket.addEventListener('close', (event) => {
  console.log('servidor fechado');
  encerra();
});

// botao direito
// TODO: CRIAR UM MENU PERSONALIZADO
document.oncontextmenu = document.body.oncontextmenu = function (ev) {
  // console.log(ev)
  console.log('direito');
  console.log(ev.clientX + " " + ev.clientY);
  return false;
}

function encerra() {
  console.log('encerrando...');
  document.getRootNode().documentElement.innerHTML = 'Desconectado...';
  window.close();
}

// Pode ser utilizada pelo codigo no HTML
function send(message) {
  socket.send(message);
}

titulo_original = null;

// processa resposta recebida
function processa(data_str) {
  try {
    data = JSON.parse(data_str);
  } catch (error) {
    console.log(error);
    return;
  }

  console.log(data);
  console.log(data['action']);

  switch (data['action']) {

    case 'title':

      if ('find' in data && titulo_original != null) {
        document.title = titulo_original;
        return;
      }

      if ('find' in data) {
        titulo_original = document.title;
      }

      document.title = data['title'];

      break;

    case 'url':
      if ('url' in data) {
        document.location.href = data['url'];
      }
      break;

    case 'close':
      document.getRootNode().documentElement.innerHTML = 'fechando...';
      window.close();
      break;

    case 'setById':
      text = data['text'];
      id = data['id'];
      tipo = data['type'];

      el = document.getElementById(id);

      if (el == null) return false;

      console.log(tipo);

      switch (tipo) {
        case 'setTextById':
          console.log('set text');
          el.innerHTML = data['text'];
          break;

        case 'setValueById':
          el.value = data['text'];
          break;

        case 'checkId':
          el.checked = data['text'];
          break;

        case 'setObject':
          obj = data['obj'];
          eval('el.' + obj + ' = "' + data['text'] + '";');
          break;

        default:

      }

      break;
    // el.text(text)

    case 'setRadioChecked':
      name_ = data['name'];
      value = data['value'];

      el = document.getElementsByName(name_);

      if (el.length > 0) {
        el.forEach((e) => {
          if (e.value == value) {
            e.checked = true;
            return;
          }
        })
      }

      break;

    case 'getRadioChecked':
      name_ = data['name'];
      el = document.getElementsByName(name_);

      resp = {
        'action': 'listen_textById',
        'id': name_,
      }
      text = null;

      if (el.length > 0) {
        el.forEach((e) => {
          if (e.checked) {
            text = e.value;
          }
        })
      }

      resp['text'] = text;
      send(JSON.stringify(resp));
      break;

    case 'getById':
      text = data['text'];
      id = data['id'];
      tipo = data['type'];

      el = document.getElementById(id);

      if (el == null) return false;

      resp = {
        'action': 'listen_textById',
        'id': id,
      }

      switch (tipo) {

        case 'getTextById':
          resp['text'] = el.innerHTML;
          break;

        case 'getValueById':
          resp['text'] = el.value;
          break;

        case 'isCheckedId':
          resp['text'] = el.checked;
          break;

        case 'getObject':
          obj = data['obj'];
          resp['text'] = eval('el.' + obj);
          break;

        case 'getFormData':
          resp['text'] = getFormData(el);
          break;

        default:

      }

      console.log(resp);
      send(JSON.stringify(resp));

      break;

    case 'cmd':

      cmd = data['cmd'];
      eval(cmd);
      break;

    case 'newPage':
      page = data['page'];
      document.getRootNode().documentElement.innerHTML = page;
      break;

    default:

  }
}

function getFormData(el) {
  if (el) {
    data_form = {};
    f = new FormData(el);
    for (const [key, value] of f) {
      console.log(`${key}: ${value}\n`);
      data_form[key] = value;
    }
    console.log(data_form);
    return data_form;
  }

}


// document.addEventListener('contextmenu', event => event.preventDefault());

// document.querySelector('body').addEventListener('mousemove', function(event) {
//   var posX = event.clientX,
//       posY = event.clientY;console.log(posX+'x'+posY)
// });

// document.execCommand(processa('{}'))
