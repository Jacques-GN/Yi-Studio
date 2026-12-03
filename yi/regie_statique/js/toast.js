/* Les messages courts (remplace alert()) : une pile de toasts en bas de la page, comme dans le wireframe. */

const $ = (id) => document.getElementById(id);

export function showToast(message) {
  const container = $("toastContainer");
  if (!container) return;
  const toast = document.createElement("div");
  toast.className = "px-3.5 py-2 bg-bgTertiary border border-borderHover text-zinc-100 text-xs font-medium rounded-lg shadow-xl transition-all duration-300 transform translate-y-2 opacity-0";
  toast.textContent = message;
  container.appendChild(toast);
  requestAnimationFrame(() => toast.classList.remove("translate-y-2", "opacity-0"));
  setTimeout(() => {
    toast.classList.add("opacity-0", "translate-y-2");
    setTimeout(() => toast.remove(), 300);
  }, 2200);
}
