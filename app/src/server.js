const { createApp } = require('./app');
const { createStore } = require('./store');

const store = createStore();
const port = Number(process.env.PORT || 3000);
const server = createApp(store).listen(port, () => console.log(`cats-vs-dogs listening on ${port} (storage: ${store.kind})`));

function shutdown() {
  server.close(async () => { await store.close(); process.exit(0); });
  setTimeout(() => process.exit(0), 5000).unref();
}
process.on('SIGTERM', shutdown);
process.on('SIGINT', shutdown);
