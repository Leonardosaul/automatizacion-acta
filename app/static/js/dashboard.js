const logoutButton = document.getElementById("logout-button");

logoutButton.addEventListener("click", async () => {
    logoutButton.disabled = true;

    try {
        const response = await fetch(
            "/api/auth/logout",
            {
                method: "POST"
            }
        );

        if (!response.ok) {
            throw new Error(
                "No se pudo cerrar la sesión"
            );
        }

        window.location.href = "/";

    } catch (error) {
        console.error(error);

        logoutButton.disabled = false;
    }
});