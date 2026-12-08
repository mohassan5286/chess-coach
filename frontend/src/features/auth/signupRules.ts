export interface SignupRule {
  label: string;
  field: "username" | "password";
  isMet: (value: string) => boolean;
}

const countMatches = (text: string, pattern: RegExp) => (text.match(pattern) ?? []).length;

export const SIGNUP_RULES: SignupRule[] = [
  {
    label: "4-20 characters, starting with a letter",
    field: "username",
    isMet: (value) => /^[a-z]/i.test(value) && value.length >= 4 && value.length <= 20,
  },
  {
    label: "At least 2 letters and 2 digits",
    field: "username",
    isMet: (value) => countMatches(value, /[a-z]/gi) >= 2 && countMatches(value, /\d/g) >= 2,
  },
  {
    label: "Password has 8 or more characters",
    field: "password",
    isMet: (value) => value.length >= 8,
  },
];
