let progressSource = null;

function connectProgress(onCompleted) {

    return new Promise((resolve, reject) => {

        progressSource = new EventSource(
            "/api/dashboard/progress"
        );

        progressSource.onopen = () => {

            resolve();

        };

        progressSource.onmessage = (event) => {

            const data = JSON.parse(
                event.data
            );

            updateProgressModal(data);

            if (
                data.completed ||
                data.error
            ) {

                progressSource.close();

                if (onCompleted) {
                    onCompleted(data);
                }

            }

        };

        progressSource.onerror = (error) => {

            console.error(error);

            progressSource.close();

            reject(error);

        };

    });
}

function updateProgressModal(data){
    document.querySelector(
        "#progress-percent"
    ).textContent = `${data.percent}%`;

    document.querySelector(
        "#progress-bar"
    ).style.width = `${data.percent}%`;

    const log = document.querySelector(
        "#progress-console"
    );

    const line = document.createElement("div");

    line.textContent = `> ${data.message}`;

    log.appendChild(line);

    log.scrollTop = log.scrollHeight;
}

function disconnectProgress(){
    if(progressSource){
        progressSource.close();
        progressSource = null;
    }
}