// 1. Referencias a los botones y vistas
const btnVerNueva = document.getElementById("btn-ver-nueva");
const btnVerLibreta = document.getElementById("btn-ver-libreta");

const vistaNuevaOrden = document.getElementById("vista-nueva-orden");
const vistaLibreta = document.getElementById("vista-libreta");

// 2. Mostrar "Nueva Orden" y ocultar "Libreta"
btnVerNueva.addEventListener("click", () => {
  vistaNuevaOrden.classList.remove("oculto");
  vistaLibreta.classList.add("oculto");
});

// 3. Mostrar "Libreta" y ocultar "Nueva Orden"
btnVerLibreta.addEventListener("click", () => {
  vistaLibreta.classList.remove("oculto");
  vistaNuevaOrden.classList.add("oculto");
  
  // Aquí después llamarás a cargarLibreta() para traer los datos actualizados
});
