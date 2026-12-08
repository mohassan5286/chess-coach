import { useState, type FormEvent } from "react";
import { api } from "@/api/client";
import { ApiError } from "@/api/http";
import Button from "@/components/ui/Button";
import Mark from "@/components/ui/Mark";
import MiniBoard from "@/components/chess/MiniBoard";
import SegmentedControl from "@/components/ui/SegmentedControl";
import { useAuth } from "./AuthProvider";
import { SIGNUP_RULES } from "./signupRules";
import "./auth.css";

type Mode = "login" | "signup";

const SHOWPIECE_FEN = "r1bq1rk1/pp2bppp/2n1pn2/3p4/2PP4/2N1PN2/PP2BPPP/R1BQ1RK1 w - - 0 9";

const MODE_OPTIONS = [
  { value: "login" as const, label: "Log in" },
  { value: "signup" as const, label: "Create account" },
];

const AUTH_MESSAGES: Record<string, string> = {
  login_failed: "Wrong username or password.",
  user_exists: "That username is taken. Try another.",
  signup_failed: "Could not create the account. Try again.",
};

const VALIDATION_MESSAGE =
  "Username: 4-20 characters, starts with a letter, at least 2 letters and 2 digits. Password: 8+ characters.";

function errorMessage(error: unknown): string {
  if (!(error instanceof ApiError)) return error instanceof Error ? error.message : "Something went wrong.";
  if (error.httpStatus === 422) return VALIDATION_MESSAGE;
  return AUTH_MESSAGES[error.body?.signal] ?? error.message;
}

export default function LoginPage() {
  const { refresh } = useAuth();
  const [mode, setMode] = useState<Mode>("login");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const isLogin = mode === "login";

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (!isLogin) await api.signup(username, password);
      await api.login(username, password);
      await refresh();
    } catch (err) {
      setError(errorMessage(err));
    }
    setBusy(false);
  };

  return (
    <div className="auth">
      <div className="auth-art" aria-hidden="true">
        <div className="board-frame">
          <MiniBoard fen={SHOWPIECE_FEN} />
        </div>
      </div>
      <div className="auth-form">
        <div className="stack stack-loose">
          <span className="wordmark">
            <Mark size={30} />
            Chess Coach
          </span>
          <div>
            <h1>{isLogin ? "Welcome back" : "Start improving"}</h1>
            <p className="muted auth-lead">
              {isLogin ? "Log in to see your games and progress." : "Create an account to review your games."}
            </p>
          </div>
          <SegmentedControl
            kind="tabs"
            label="Account"
            value={mode}
            onChange={setMode}
            options={MODE_OPTIONS}
          />
          <form className="stack" onSubmit={submit} noValidate>
            <label className="field">
              <span>Username</span>
              <input
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                autoComplete="username"
                autoCapitalize="none"
                spellCheck={false}
              />
            </label>
            <label className="field">
              <span>Password</span>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete={isLogin ? "current-password" : "new-password"}
              />
            </label>
            {!isLogin && (
              <ul className="rules" aria-label="Account requirements">
                {SIGNUP_RULES.map((rule) => {
                  const met = rule.isMet(rule.field === "username" ? username : password);
                  return (
                    <li key={rule.label} data-met={met}>
                      <span aria-hidden="true">{met ? "✓" : "○"}</span>
                      {rule.label}
                      <span className="sr-only">{met ? " (met)" : " (not met)"}</span>
                    </li>
                  );
                })}
              </ul>
            )}
            {error && (
              <div className="error" role="alert">
                {error}
              </div>
            )}
            <Button type="submit" wide loading={busy}>
              {isLogin ? "Log in" : "Create account"}
            </Button>
          </form>
        </div>
      </div>
    </div>
  );
}
