// The native disclosure also works without JavaScript.
const researchMenu = document.querySelector('.research-menu');
if (researchMenu) {
  const details = researchMenu.querySelector('details');
  const toggle = details.querySelector('summary');
  const close = () => { details.open = false; };
  document.addEventListener('pointerdown', event => {
    if (!researchMenu.contains(event.target)) close();
  });
  document.addEventListener('focusin', event => {
    if (!researchMenu.contains(event.target)) close();
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && details.open) {
      close();
      toggle.focus();
    }
  });
}
