export const capitalize = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);

export const formatPercent = (value: number | null | undefined, digits?: number) =>
  value != null && Number.isFinite(value) ? `${digits === undefined ? value : value.toFixed(digits)}%` : "-";

export const formatDate = (iso: string, dateStyle: "medium" | "long" = "medium") =>
  new Date(iso).toLocaleDateString(undefined, { dateStyle });

export function splitOpening(fullName: string | null | undefined): { name: string; variation: string } {
  const [name = "", ...rest] = (fullName ?? "").split(": ");
  return { name, variation: rest.join(": ") };
}
