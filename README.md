<p align="center">
  <img src="./docs/header.svg" width="100%" alt="Agrostat. A block of soil with wheat and a sensor, in a field at sunset" />
</p>

**Agrostat** is a farm dashboard our team, Bitverse, built for a hackathon. It takes a soil and air reading, says what it means for the crop and compares market prices, in English or Hindi.

<p align="center">
  <img src="./docs/dashboard.webp" width="100%" alt="The Agrostat dashboard in guest mode, with temperature, humidity, soil moisture and crop advice" />
</p>

<p align="center"><sub>The dashboard in guest mode, on its built-in sample reading.</sub></p>

## Open the dashboard

You need Node.js. No keys are needed for a first look.

```sh
cd web
npm install
npm run dev
```

Open the address it prints and choose **Continue as Guest**. The test buttons switch between dry soil, wet soil, high heat and disease risk, so you can see the advice change without a sensor.

To use sign-in, copy [web/.env.example](./web/.env.example) to `web/.env` and fill in your own Firebase project.

## Where a reading goes

1. **Field.** An ESP32 board prints temperature, humidity and soil moisture over USB.
2. **Bridge.** [iot_serial_bridge.py](./backend/iot_serial_bridge.py) reads the port and passes each reading on.
3. **Backend.** The [FastAPI server](./backend/server.py) keeps the latest reading and answers the dashboard.
4. **Dashboard.** The [web app](./web/src) asks the backend first, then the cloud database. If neither answers, it shows the sample reading.

> [!NOTE]
> Cloud sync is off until you set a database address, so readings stay on your computer. To turn it on, copy [backend/.env.example](./backend/.env.example) to `backend/.env` and put your Firebase Realtime Database address in `FIREBASE_DATABASE_URL`. For the web app, put the same address in `VITE_FIREBASE_DATABASE_URL` in `web/.env`.

## What the advice is based on

Rules and small bundled datasets, not trained models. You can read each one.

| Question | How it answers |
| --- | --- |
| [Is disease likely?](./backend/ml_models/loss_prevention_engine.py) | Works out how thirsty the air is from temperature and humidity, then checks a crop table |
| [Where should I sell?](./backend/ml_models/mandi_arbitrage_engine.py) | Compares prices between markets, less the cost of getting there |
| [What should I grow?](./backend/ml_models/crop_recommender_engine.py) | Scores crops against the soil and weather you give it |
| [Ask a farming question](./backend/ml_models/kcc_agrobot_engine.py) | Matches keywords to a set of stored answers |

Treat it as a prototype. Check with a local expert before acting on its advice.

<p align="center">
  <a href="https://github.com/raghavatgit/AnxiouslyOptimized"><img src="./docs/next.svg" width="100%" alt="Next stop: AnxiouslyOptimized" /></a>
</p>

[Raghav Goyal](https://github.com/raghavatgit) · [Issues](https://github.com/raghavatgit/Bitverse-Agrostat/issues) · [MIT license](./LICENSE)
