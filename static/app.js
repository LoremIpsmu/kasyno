"use strict";

let csrfToken = "";
const authView = document.querySelector("#auth-view");
const gameView = document.querySelector("#game-view");
const authMessage = document.querySelector("#auth-message");
const gameMessage = document.querySelector("#game-message");

function showMessage(element, message, isError = false) {
  element.textContent = message;
  element.className = `message ${isError ? "error" : "success"}`;
}

async function request(path, data, authenticated = false) {
  const headers = { "Content-Type": "application/json" };
  if (authenticated) headers["X-CSRF-Token"] = csrfToken;
  const response = await fetch(path, {
    method: "POST",
    credentials: "same-origin",
    headers,
    body: JSON.stringify(data),
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "Wystąpił błąd.");
  return result;
}

function displayHistory(history) {
  const list = document.querySelector("#history");
  list.replaceChildren();
  if (history.length === 0) {
    const item = document.createElement("li");
    item.textContent = "Brak rozegranych rund.";
    list.append(item);
    return;
  }
  for (const game of history) {
    const item = document.createElement("li");
    const result = game.delta > 0 ? `wygrana +${game.delta}` : `przegrana ${game.delta}`;
    item.textContent = `Stawka: ${game.bet} · wynik kostki: ${game.roll} · ${result} · saldo: ${game.balance_after}`;
    list.append(item);
  }
}

function showGame(account, history = []) {
  csrfToken = account.csrfToken;
  document.querySelector("#username").textContent = account.username;
  document.querySelector("#balance").textContent = account.balance;
  displayHistory(history);
  authView.hidden = true;
  gameView.hidden = false;
  authMessage.textContent = "";
}

function showAuth() {
  csrfToken = "";
  gameView.hidden = true;
  authView.hidden = false;
}

document.querySelector("#show-login").addEventListener("click", () => {
  document.querySelector("#login-form").hidden = false;
  document.querySelector("#register-form").hidden = true;
  document.querySelector("#show-login").classList.add("active");
  document.querySelector("#show-register").classList.remove("active");
  authMessage.textContent = "";
});

document.querySelector("#show-register").addEventListener("click", () => {
  document.querySelector("#register-form").hidden = false;
  document.querySelector("#login-form").hidden = true;
  document.querySelector("#show-register").classList.add("active");
  document.querySelector("#show-login").classList.remove("active");
  authMessage.textContent = "";
});

for (const [formId, route] of [["login-form", "/api/login"], ["register-form", "/api/register"]]) {
  document.querySelector(`#${formId}`).addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    if (!form.reportValidity()) return;
    const fields = new FormData(form);
    try {
      const account = await request(route, {
        username: fields.get("username"),
        password: fields.get("password"),
      });
      form.reset();
      showGame(account, account.history || []);
    } catch (error) {
      showMessage(authMessage, error.message, true);
    }
  });
}

document.querySelector("#logout").addEventListener("click", async () => {
  try {
    await request("/api/logout", {}, true);
    showAuth();
    showMessage(authMessage, "Wylogowano.");
  } catch (error) {
    showMessage(gameMessage, error.message, true);
  }
});

document.querySelector("#game-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!event.currentTarget.reportValidity()) return;
  const bet = Number(document.querySelector("#bet").value);
  try {
    const result = await request("/api/play", { bet }, true);
    document.querySelector("#balance").textContent = result.balance;
    showMessage(gameMessage, result.won
      ? `Wypadło ${result.roll}. Wygrana! Zyskujesz ${result.delta} tokenów.`
      : `Wypadło ${result.roll}. Tym razem bez wygranej.`);
    const account = await fetch("/api/me", { credentials: "same-origin" }).then((response) => response.json());
    if (account.history) displayHistory(account.history);
  } catch (error) {
    showMessage(gameMessage, error.message, true);
  }
});

async function restoreSession() {
  try {
    const response = await fetch("/api/me", { credentials: "same-origin" });
    if (!response.ok) return;
    const account = await response.json();
    showGame(account, account.history);
  } catch {
    showAuth();
  }
}

restoreSession();
