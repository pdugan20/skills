export function Button(label, onClick) {
  const button = document.createElement("button");
  button.textContent = label;
  button.style.cssText =
    "background: var(--color-accent); color: white; border: 0; border-radius: var(--radius-card); padding: var(--space-2) var(--space-4);";
  button.addEventListener("click", onClick);
  return button;
}

export function Card(children) {
  const card = document.createElement("section");
  card.style.cssText = "border-radius: var(--radius-card); padding: var(--space-8); box-shadow: 0 1px 3px rgb(0 0 0 / 0.12);";
  card.append(...children);
  return card;
}
