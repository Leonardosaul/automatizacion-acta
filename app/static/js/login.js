const loginForm = document.getElementById("login-form");
const loginButton = document.getElementById("login-button");
const loginError = document.getElementById("login-error");

loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    hideError();
    setLoading(true);

    const username = document
        .getElementById("username")
        .value
        .trim();

    const password = document
        .getElementById("password")
        .value;

    try {
        const response = await fetch("/api/auth/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                username,
                password
            })
        });

        const data = await response.json();

        if (!response.ok) {
            showError(
                data.detail ?? "No se pudo iniciar sesión"
            );

            return;
        }

        window.location.href = "/dashboard";

    } catch (error) {
        showError(
            "No se pudo conectar con el servidor"
        );
    } finally {
        setLoading(false);
    }
});


function showError(message) {
    loginError.textContent = message;
    loginError.classList.remove("d-none");
}


function hideError() {
    loginError.textContent = "";
    loginError.classList.add("d-none");
}


function setLoading(isLoading) {
    loginButton.disabled = isLoading;

    loginButton.textContent = isLoading
        ? "INICIANDO SESIÓN..."
        : "INICIAR SESIÓN";
}