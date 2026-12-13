const menu = document.querySelector('#menu');
function toggle(open) {
  menu.setAttribute('aria-expanded', String(open));
  document.querySelector('#nav').classList.toggle('open',open);
}
menu.onclick = () => toggle(menu.getAttribute('aria-expanded') !== 'true');
document.addEventListener('keydown',event=>{
  if (event.key==='Escape' && menu.getAttribute('aria-expanded')==='true') {
    toggle(false);
    menu.focus();
  }
});
document.querySelectorAll('[data-print]').forEach(button=>button.onclick=()=>window.print());
