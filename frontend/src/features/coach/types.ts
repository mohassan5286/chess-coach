export interface Message {
  id: string;
  role: "user" | "coach";
  text: string;
  failed?: boolean;
  question?: string;
}
