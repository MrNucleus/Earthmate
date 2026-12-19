// The native side owns credentials and validates each lookup before dispatch.
window.earthMateQt = (() => {
  const pending = new Map();
  let sequence = 0;
  const ready = new Promise(resolve => {
    new QWebChannel(qt.webChannelTransport, channel => {
      const api = channel.objects.reader;
      api.answered.connect((id, result) => {
        const job = pending.get(id);
        if (!job) return;
        clearTimeout(job.timer);
        pending.delete(id);
        if (result) job.resolve(JSON.parse(result));
        else job.reject(new Error('Reading request failed'));
      });
      api.modeChanged.connect(() => {
        const label = document.querySelector('#mate header small');
        if (label && course?.id === 'econ') {
          label.textContent = api.online ? 'DeepSeek · AI' : local(['教材示例','Demo','Demo','Mẫu']);
        }
      });
      resolve(api);
    });
  });
  return {
    mode: async () => ({mode: (await ready).online ? 'ai' : 'mock'}),
    async request(payload) {
      const api = await ready;
      return new Promise((resolve, reject) => {
        const id = ++sequence;
        const timer = setTimeout(() => {
          pending.delete(id);
          reject(new Error('Reading request timed out'));
        }, 30000);
        pending.set(id, {resolve, reject, timer});
        api.ask(id, JSON.stringify(payload));
      });
    }
  };
})();
