import { Button, Card } from "./components.js";

const heading = document.createElement("h1");
heading.textContent = "No projects yet";
const body = document.createElement("p");
body.textContent = "Create a project to start tracking work.";
body.style.color = "var(--color-muted)";

document.getElementById("app").append(Card([heading, body, Button("Create project", () => {})]));
