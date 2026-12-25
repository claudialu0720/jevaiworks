(() => {
  const Context = window.AudioContext || window.webkitAudioContext;
  const buffers = new WeakMap();
  const offsets = new WeakMap();
  // A single output also keeps separate comparisons on one page mutually exclusive.
  let context, volume, playing, pending, fadeDone, idleTimer;

  function suspendWhenIdle() {
    clearTimeout(idleTimer);
    if (playing || pending) return;
    idleTimer = setTimeout(() => {
      if (!playing && !pending && context?.state === 'running') context.suspend();
    }, 1000);
  }

  function report({ root, button }, action) {
    root.dispatchEvent(new CustomEvent('journal:noise', {
      bubbles: true,
      detail: { action, noiseType: button.dataset.noise },
    }));
  }

  function endLoading(error = false) {
    if (!pending) return;
    const { button, status, controller, timeout } = pending;
    clearTimeout(timeout);
    controller.abort();
    button.removeAttribute('aria-busy');
    status.textContent = error ? status.dataset.error : '';
    pending = null;
    suspendWhenIdle();
  }

  function stop(pause = false) {
    if (!playing) return;
    const { button, source, envelope, started, offset } = playing;
    const now = context.currentTime;
    const end = context.state === 'running' ? now + 0.1 : now;
    offsets.set(button, (offset + end - started) % source.buffer.duration);
    envelope.gain.setTargetAtTime(0, now, 0.012);
    fadeDone = new Promise(resolve => {
      source.onended = () => {
        source.disconnect();
        envelope.disconnect();
        resolve();
      };
    });
    source.stop(end);
    button.setAttribute('aria-pressed', 'false');
    if (pause) report(playing, 'pause');
    playing = null;
    suspendWhenIdle();
  }

  function openAudio() {
    context = new Context();
    volume = context.createGain();
    volume.connect(context.destination);
    context.onstatechange = () => {
      // An interruption (for example, a phone call) needs a fresh user gesture.
      if (context.state !== 'running' && playing) stop();
    };
  }

  async function load({ button, controller }) {
    if (buffers.has(button)) return buffers.get(button);
    const response = await fetch(button.dataset.src, { signal: controller.signal });
    if (!response.ok) throw new Error('Could not load sample');
    const audio = await context.decodeAudioData(await response.arrayBuffer());
    buffers.set(button, audio);
    return audio;
  }

  async function select(root, button, slider, status) {
    const cancel = pending?.button === button;
    const switching = Boolean(playing || pending?.switching);
    endLoading();
    if (cancel) return;
    if (playing?.button === button) return stop(true);
    stop();

    const request = { root, button, switching, status, controller: new AbortController() };
    pending = request;
    button.setAttribute('aria-busy', 'true');
    status.textContent = status.dataset.loading;
    request.timeout = setTimeout(() => endLoading(true), 30000);
    try {
      // Unlock audio in the click handler, before waiting for the network.
      if (!context) openAudio();
      const [audio] = await Promise.all([load(request), context.resume(), fadeDone]);
      if (pending !== request) return;
      if (context.state !== 'running') return endLoading(true);
      const source = context.createBufferSource();
      const envelope = context.createGain();
      source.buffer = audio;
      source.loop = true;
      source.connect(envelope);
      envelope.connect(volume);
      const started = context.currentTime;
      const offset = offsets.get(button) || 0;
      volume.gain.setValueAtTime(slider.valueAsNumber / 100, started);
      envelope.gain.setValueAtTime(0, started);
      envelope.gain.setTargetAtTime(1, started, 0.018);
      source.start(started, offset);
      playing = { root, button, source, envelope, started, offset };
      endLoading();
      button.setAttribute('aria-pressed', 'true');
      report(playing, switching ? 'switch' : 'play');
    } catch {
      if (pending === request) endLoading(true);
    }
  }

  for (const root of document.querySelectorAll('[data-noise-player]')) {
    const status = root.querySelector('[data-noise-status]');
    if (!Context) {
      root.querySelector('[data-noise-controls]').hidden = true;
      status.textContent = status.dataset.error;
      continue;
    }
    const slider = root.querySelector('input[type="range"]');
    const output = root.querySelector('output');
    output.value = slider.value + '%';
    slider.addEventListener('input', () => {
      output.value = slider.value + '%';
      if (playing?.root === root) {
        volume.gain.setTargetAtTime(slider.valueAsNumber / 100, context.currentTime, 0.01);
      }
    });
    for (const button of root.querySelectorAll('button[data-noise]')) {
      button.addEventListener('click', () => select(root, button, slider, status));
    }
    root.querySelector('[data-noise-controls]').removeAttribute('inert');
  }

  window.addEventListener('pagehide', () => {
    endLoading();
    if (!context) return;
    stop();
    clearTimeout(idleTimer);
    context.onstatechange = null;
    context.close();
    context = volume = fadeDone = null;
  });
})();
