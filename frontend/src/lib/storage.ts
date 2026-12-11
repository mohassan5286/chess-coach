export const safeStorage = {
  get(store: Storage, key: string): string | null {
    try {
      return store.getItem(key);
    } catch {
      return null;
    }
  },
  set(store: Storage, key: string, value: string): void {
    try {
      store.setItem(key, value);
    } catch {
      return;
    }
  },
  remove(store: Storage, key: string): void {
    try {
      store.removeItem(key);
    } catch {
      return;
    }
  },
};
