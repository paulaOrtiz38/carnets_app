// Agregar figura al canvas

document.querySelectorAll('.btn-figura').forEach(btn => {
  //console.info('add shape')
  let template_id = templateId();
  btn.addEventListener('click', function() {
    const tipoFigura = this.dataset.figura;
    
    const elemento = {
      id: null,
      tipo: 'shape',
      figura_tipo: tipoFigura,
      x: 50,
      y: 50,
      width: 120,
      height: 120,
      background_color: '#a3a3a3',
      border_color: '#000000',
      fill_color: '#a3a3a3',
      border_width: 0,
      opacity: 1.0,
      plantillaId: template_id
    };
    console.info(elemento);
    crearElementoEnCanvas(elemento);
    guardarFiguraEnBD(elemento);
  });
});


function guardarFiguraEnBD(elem) {
  let caraActual = sideCard();
  return fetch("/templates/api/save-elemento/", {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
    body: JSON.stringify({
      id: elem.id, // null = crear, numero = actualizar
      plantilla_id: plantillaId,
      texto_fijo: elem.figura_tipo,
      tipo: elem.tipo,
      figura_tipo: elem.figura_tipo,
      x: Math.round(elem.x),
      y: Math.round(elem.y),
      width: Math.round(elem.width),
      height: Math.round(elem.height),
      border_color: elem.border_color,
      border_width: elem.border_width,
      opacity: elem.opacity,
      background_color:elem.background_color,
      fill_color:elem.fill_color,
      cara: caraActual,
      color:elem.fill_color,
    })
  })
  .then(r => r.json())
  .then(data => {
    // AQUÍ ESTABA EL BUG: no actualizabas el id con el que te devuelve Django
    if (data.id && !elem.id) {
      elem.id = data.id; // <-- ahora ya tiene id real de BD
      if (elem._div) {
        elem._div.dataset.id = data.id;
        elem._div.dataset.temp = '0';
      }
    }
    return data;
  });
}

function crearElementoEnCanvas(elem) {
  const div = document.createElement('div');
  div.className = 'elemento-draggable figura';

  div.dataset.id = elem.id || 'temp-' + Date.now();
  div.dataset.temp = elem.id ? '0' : '1';
  div.style.left = elem.x + 'px';
  div.style.top = elem.y + 'px';
  div.style.width = elem.width + 'px';
  div.style.height = elem.height + 'px';
  div.style.position = 'absolute';
  div.style.cursor = 'move';
  div.style.opacity = elem.opacity;

  // Dibuja la forma con CSS / SVG
  let inner = '';
  if (elem.figura_tipo === 'circulo') {
    div.style.backgroundColor = elem.fill_color;
    div.style.borderRadius = '50%';
    div.style.border = `${elem.border_width}px solid ${elem.border_color}`;
  } else if (elem.figura_tipo === 'cuadrado' || elem.figura_tipo === 'rectangulo') {
    div.style.backgroundColor = elem.fill_color;
    div.style.border = `${elem.border_width}px solid ${elem.border_color}`;
  } else if (elem.figura_tipo === 'triangulo') {
    // Triángulo con clip-path
    div.style.backgroundColor = elem.fill_color;
    div.style.clipPath = 'polygon(50% 0%, 0% 100%, 100% 100%)';
    div.style.border = 'none';
  } else if (elem.figura_tipo === 'estrella') {
    // Estrella con clip-path
    div.style.backgroundColor = elem.fill_color;
    div.style.clipPath = 'polygon(50% 0%, 61% 35%, 98% 35%, 68% 57%, 79% 91%, 50% 70%, 21% 91%, 32% 57%, 2% 35%, 39% 35%)';
  }

  div.innerHTML = inner;
  
  // Click selecciona y muestra panel
  div.addEventListener('click', function(e) {
    e.stopPropagation();
    seleccionarFigureElemento(elem);
  });

    // Hacer draggable y resizable
  hacerFigureDraggable(div,elem);
  hacerFigureResizable(div);
  document.getElementById('canvas').appendChild(div);

  // Guarda referencia del div en el objeto
  elem._div = div;
  return div;
}

function seleccionarFigureElemento(elem) {
  window.elementoSeleccionado = elem;
  document.getElementById('panel-figura').style.display = 'block';
  document.getElementById('figura-fill-color').value = elem.fill_color;
  document.getElementById('figura-border-color').value = elem.border_color;
  document.getElementById('figura-border-width').value = elem.border_width;
  document.getElementById('figura-opacity').value = elem.opacity * 100;
  document.getElementById('opacity-val').textContent = Math.round(elem.opacity * 100);
  document.getElementById('border-width-val').textContent = elem.border_width;
}

// Listeners de propiedades
document.getElementById('figura-fill-color').addEventListener('input', function(e) {
  if (!window.elementoSeleccionado) return;
  window.elementoSeleccionado.fill_color = e.target.value;
  window.elementoSeleccionado.background_color = e.target.value;
  actualizarFigureElementoVisual(window.elementoSeleccionado);
  guardarFiguraEnBD(window.elementoSeleccionado);
});

document.getElementById('figura-border-color').addEventListener('input', function(e) {
  if (!window.elementoSeleccionado) return;
  window.elementoSeleccionado.border_color = e.target.value;
  actualizarFigureElementoVisual(window.elementoSeleccionado);
  guardarFiguraEnBD(window.elementoSeleccionado);
});

document.getElementById('figura-opacity').addEventListener('input', function(e) {
  if (!window.elementoSeleccionado) return;
  const op = e.target.value / 100;
  window.elementoSeleccionado.opacity = op;
  document.getElementById('opacity-val').textContent = e.target.value;
  actualizarFigureElementoVisual(window.elementoSeleccionado);
  guardarFiguraEnBD(window.elementoSeleccionado);
});

document.getElementById('figura-border-width').addEventListener('input', function(e) {
  if (!window.elementoSeleccionado) return;
  window.elementoSeleccionado.border_width = parseInt(e.target.value);
  document.getElementById('border-width-val').textContent = e.target.value;
  actualizarFigureElementoVisual(window.elementoSeleccionado);
  guardarFiguraEnBD(window.elementoSeleccionado);
});

function actualizarFigureElementoVisual(elem) {
  console.info("*****",elem);
  const div = document.querySelector(`.elemento-draggable[data-id="${elem.id}"]`);
  if (!div) return;
  div.style.backgroundColor = elem.fill_color;
  div.style.opacity = elem.opacity;
  div.style.border = `${elem.border_width}px solid ${elem.border_color}`;
  // Para triangulo/estrella, el borde no se ve con clip-path, solo relleno
}

function hacerFigureDraggable(el,elem) {
  let pos1 = 0, pos2 = 0, pos3 = 0, pos4 = 0;
  el.onmousedown = dragMouseDown;

  function dragMouseDown(e) {
    e.preventDefault();
    pos3 = e.clientX;
    pos4 = e.clientY;
    document.onmouseup = closeDragElement;
    document.onmousemove = elementDrag;
  }

  function elementDrag(e) {
    e.preventDefault();
    pos1 = pos3 - e.clientX;
    pos2 = pos4 - e.clientY;
    pos3 = e.clientX;
    pos4 = e.clientY;
    el.style.top = (el.offsetTop - pos2) + "px";
    el.style.left = (el.offsetLeft - pos1) + "px";
  }

  function closeDragElement() {
    document.onmouseup = null;
    document.onmousemove = null;
    // SOLO actualiza posición, NO crea uno nuevo
    elem.x = el.offsetLeft;
    elem.y = el.offsetTop;
    // Usa el mismo id que ya tiene
    guardarFiguraEnBD(elem);
    
  }
}

function hacerFigureResizable(el) {
  // Agrega un handle pequeño para resize
  const handle = document.createElement('div');
  handle.style.width = '20px';
  handle.style.height = '20px';
  handle.style.background = '#2a944d';
  handle.style.position = 'absolute';
  handle.style.right = '0';
  handle.style.bottom = '0';
  handle.style.cursor = 'se-resize';
  el.appendChild(handle);

  handle.addEventListener('mousedown', function(e) {
    e.stopPropagation();
    let startX = e.clientX, startY = e.clientY;
    let startWidth = parseInt(document.defaultView.getComputedStyle(el).width, 10);
    let startHeight = parseInt(document.defaultView.getComputedStyle(el).height, 10);

    function doDrag(e) {
      el.style.width = (startWidth + e.clientX - startX) + 'px';
      el.style.height = (startHeight + e.clientY - startY) + 'px';
    }

    function stopDrag() {
      document.removeEventListener('mousemove', doDrag);
      document.removeEventListener('mouseup', stopDrag);
      window.elementoSeleccionado.width = parseInt(el.style.width);
      window.elementoSeleccionado.height = parseInt(el.style.height);
      guardarFiguraEnBD(window.elementoSeleccionado);
    }

    document.addEventListener('mousemove', doDrag);
    document.addEventListener('mouseup', stopDrag);
  });
}
