export function readForm(event) {
  return Object.fromEntries(new FormData(event.currentTarget).entries());
}

export function emptyToNull(value) {
  return value === "" ? null : value;
}

export function compactPayload(payload) {
  return Object.fromEntries(
    Object.entries(payload).filter(([, value]) => value !== "" && value !== undefined),
  );
}
