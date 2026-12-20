// Detached, synthetic client observations for the Reserved 311 proposal.
// No endpoint, credentials, execution or artifact bytes are consumed here.
export function reviewComputeTrace(events) {
  if (!Array.isArray(events) || !events.length || events.length > 256)
    throw new Error('TRACE_SIZE');
  let phase = 'start';
  let cleanup;
  let cancelled = false;
  let verified = false;
  let delivered = false;
  const attempt = events[0]?.attempt;
  if (typeof attempt !== 'string' || !attempt.trim() || attempt.length > 128)
    throw new Error('ATTEMPT_REQUIRED');
  for (const event of events) {
    if (event?.attempt !== attempt) throw new Error('ATTEMPT_CHANGED');
    const action = event.action;
    if (delivered) throw new Error('ALREADY_DELIVERED');
    if (action === 'cancel' && phase !== 'start') {
      cancelled = true;
      continue;
    }
    if (action === 'deliver') {
      if (!verified || cancelled || !cleanup || event.current !== true)
        throw new Error('DELIVERY_WITHHELD');
      delivered = true;
      continue;
    }
    if (cleanup) throw new Error('AFTER_CLEANUP');
    if (action === 'cleanup') {
      if (phase === 'start' || !['confirmed', 'unconfirmed'].includes(event.result))
        throw new Error('INVALID_CLEANUP');
      cleanup = event.result;
      continue;
    }
    if (cancelled) throw new Error('AFTER_CANCELLATION');
    if (action === 'submit') {
      if (phase !== 'start') throw new Error('RESUBMISSION');
      phase = 'submitted';
    } else if (action === 'ambiguous' && phase === 'submitted') {
      phase = 'unknown';
    } else if (action === 'unavailable' && phase === 'unknown') {
      phase = 'unresolved';
    } else if (action === 'receipt' && ['submitted', 'unknown', 'queued', 'running'].includes(phase)) {
      if (!['queued', 'running', 'completed', 'failed', 'cancelled'].includes(event.state) ||
          (phase === 'running' && event.state === 'queued')) throw new Error('INVALID_RECEIPT');
      phase = event.state;
    } else if (action === 'verified' && phase === 'completed' && !verified) {
      verified = true;
    } else throw new Error('INVALID_TRANSITION');
  }
  if (!cleanup) throw new Error('CLEANUP_MISSING');
  return { execution: ['completed', 'failed', 'cancelled'].includes(phase) ? phase : 'unknown',
    cleanup, delivered };
}
