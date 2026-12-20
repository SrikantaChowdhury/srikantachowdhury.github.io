// Native details keeps the menu usable with touch, keyboard or no JavaScript.
const researchMenu = document.querySelector('.research-menu');
if (researchMenu) {
  const details = researchMenu.querySelector('details');
  const toggle = details.querySelector('summary');
  let dismissal;
  function close() {
    clearTimeout(dismissal);
    details.open = false;
  }
  researchMenu.addEventListener('pointerenter', event => {
    clearTimeout(dismissal);
    if (event.pointerType === 'mouse') details.open = true;
  });
  researchMenu.addEventListener('pointerleave', event => {
    if (event.pointerType !== 'mouse') return;
    // Give the pointer time to cross the edge of the menu.
    dismissal = setTimeout(() => {
      if (!details.querySelector('a:focus-visible, summary:focus-visible')) close();
    }, 160);
  });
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
