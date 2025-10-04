// NASA API Functions
async function fetchNASAData() {
  try {
    const res = await fetch('/api/nasa/');
    const data = await res.json();
    console.log("NASA APOD данные:", data);

    if (data.url && document.querySelector("#nasa-image")) {
      document.querySelector("#nasa-image").src = data.url;
      document.querySelector("#nasa-title").textContent = data.title;
    }
  } catch (err) {
    console.error("Ошибка загрузки NASA:", err);
  }
}

async function fetchNASAWeather() {
  try {
    const res = await fetch('/api/nasa-weather/');
    const data = await res.json();
    console.log("NASA Weather данные:", data);

    // Обработка данных погоды (если нужно отобразить)
    if (data && document.querySelector("#current-temp")) {
      // Здесь можно обработать данные NASA и отобразить
    }
  } catch (err) {
    console.error("Ошибка загрузки погоды NASA:", err);
  }
}

async function fetchWeather10Days() {
  try {
    const res = await fetch('/api/nasa/');
    const data = await res.json();
    console.log("Данные для прогноза:", data);

    const forecastContainer = document.querySelector("#forecast-10days");
    if (forecastContainer) {
      forecastContainer.innerHTML = "";

      // Генерируем прогноз на 10 дней (тестовые данные)
      const days = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс', 'Пн', 'Вт', 'Ср'];
      for (let i = 0; i < 10; i++) {
        const temp = 18 + Math.round(Math.random() * 10);
        forecastContainer.innerHTML += `
          <div class="forecast-day">
            <p>${days[i]}</p>
            <p>${temp}°C</p>
            <p>Ясно</p>
          </div>
        `;
      }
    }
  } catch (err) {
    console.error("Ошибка загрузки прогноза:", err);
  }
}

// Вызов при загрузке
fetchNASAData();
fetchNASAWeather();
fetchWeather10Days();