import './compat.js';
import { Component } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App.jsx';
import { enApp } from './nativo.js';
import './estilos.css';

// Si algo falla al dibujar, la persona ve cómo seguir en lugar de una pantalla en blanco.
class Red extends Component {
  state = { error: null };
  static getDerivedStateFromError(error) { return { error }; }
  render() {
    if (!this.state.error) return this.props.children;
    return (
      <main className="falla">
        <h1>Algo falló en Andén</h1>
        <p>Vuelve a cargar la app. Tus favoritos siguen guardados.</p>
        <button className="boton" onClick={() => location.reload()}>Volver a cargar</button>
        <pre>{String(this.state.error)}</pre>
      </main>
    );
  }
}
// Desenfocar lo que hay detrás de las tarjetas cuesta: con poca memoria se dibujan lisas
if (navigator.deviceMemory < 3) document.documentElement.dataset.liso = '';
createRoot(document.getElementById('root')).render(<Red><App /></Red>);

// Funcionar sin internet. Se omite en la vista previa publicada (no se permite) y al programar con Vite (estorba).
const programando = document.querySelector('script[src*="@vite/client"]');
if ('serviceWorker' in navigator && !window.ANDEN_VISTA && !enApp && !programando && /^https?:$/.test(location.protocol)) {
  addEventListener('load', () => navigator.serviceWorker.register('./sw.js').catch(() => {}));
}
