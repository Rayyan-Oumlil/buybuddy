import { useState } from "react"

import { t } from "@/lib/text"
import { CopyButton } from "./CopyButton"

// Sends a form's fields, and shows what went wrong next to its button.
const Form = ({ fields, submit, onSubmit, done, danger, children }) => {
  const [state, setState] = useState({})

  const send = async (event) => {
    event.preventDefault()
    const form = event.currentTarget
    setState({ busy: true })
    try {
      await onSubmit(Object.fromEntries(new FormData(form)))
      form.reset()
      setState({ done: true })
    } catch (error) {
      console.error("Account request failed:", error)
      setState({ error: t.errors[error.code] ?? t.dialogFailed })
    }
  }

  return (
    <form className="form" onSubmit={send}>
      {fields.map(({ label, ...input }) => (
        <label key={input.name}>
          {label}
          <input className="field" required {...input} />
        </label>
      ))}
      {state.error && <p role="alert" style={{ color: "#C2413A" }}>{state.error}</p>}
      {state.done && done && <p role="status" className="g">{done}</p>}
      <button className="btn go" disabled={state.busy} style={danger && { background: "#C2413A", borderColor: "#C2413A" }}>{submit}</button>
      {children}
    </form>
  )
}

// The browser's own check accepts "me@host", which the server refuses.
const email = { name: "email", type: "email", autoComplete: "username", maxLength: 254, pattern: "[^@\\s]+@[^@\\s]+\\.[^@\\s]+" }
const known = { name: "password", type: "password", autoComplete: "current-password", maxLength: 128 }
const chosen = { type: "password", autoComplete: "new-password", minLength: 8, maxLength: 128 }

const MODES = {
  signIn: { path: "/sign-in", fields: () => [{ ...email, label: t.email }, { ...known, label: t.password }] },
  signUp: { path: "", fields: () => [{ ...email, label: t.email }, { ...chosen, name: "password", label: t.choosePassword }] },
  recover: {
    path: "/recover",
    fields: () => [
      { ...email, label: t.email },
      { name: "code", label: t.recoveryCode, autoComplete: "off", maxLength: 40 },
      { ...chosen, name: "password", label: t.newPassword },
    ],
  },
}

const GoogleButton = () => (
  <a className="btn" href="/api/v1/account/google">
    <svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true">
      <path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.300 0 24 0 14.600 0 6.500 5.400 2.600 13.200l7.900 6.200C12.400 13.700 17.700 9.500 24 9.500z" />
      <path fill="#4285F4" d="M47 24.600c0-1.600-.2-3.100-.4-4.600H24v9h12.900c-.6 3-2.200 5.500-4.800 7.200l7.700 6C44.400 38 47 31.900 47 24.600z" />
      <path fill="#FBBC05" d="M10.500 28.600a14.500 14.500 0 0 1 0-9.200l-7.900-6.200a24 24 0 0 0 0 21.600l7.900-6.200z" />
      <path fill="#34A853" d="M24 48c6.500 0 11.900-2.100 15.900-5.800l-7.700-6c-2.200 1.500-4.900 2.300-8.200 2.300-6.300 0-11.600-4.200-13.500-9.900l-7.900 6.200C6.500 42.600 14.600 48 24 48z" />
    </svg>
    {t.withGoogle}
  </a>
)

const SignedOut = ({ account, googleSignIn, onDone, onPrivacy }) => {
  const problem = t.errors[new URLSearchParams(window.location.search).get("error")] // set when Google sends someone back
  const [mode, setMode] = useState("signIn")
  const { path, fields } = MODES[mode]
  const text = t.account[mode]

  const submit = async (form) => {
    await account.enter(path, form)
    if (mode === "signIn") onDone()
  }

  return (
    <div className="card" style={{ gap: 18 }}>
      <h1 className="d" style={{ fontSize: 30 }}>{text.title}</h1>
      <p className="m" style={{ lineHeight: 1.6 }}>{text.about}</p>
      {problem && <p role="alert" style={{ color: "#C2413A" }}>{problem}</p>}
      {googleSignIn && mode !== "recover" && <GoogleButton />}
      <Form key={mode} fields={fields()} submit={text.submit} onSubmit={submit} />
      <div style={{ display: "flex", flexDirection: "column" }}>
        {Object.keys(MODES).filter((other) => other !== mode).map((other) => (
          <button className="text" key={other} onClick={() => setMode(other)}>{t.account[other].link}</button>
        ))}
        <button className="text" onClick={onPrivacy}>{t.privacy}</button>
      </div>
    </div>
  )
}

const RecoveryCode = ({ account, onDone }) => (
  <div className="card" style={{ gap: 18 }}>
    <h1 className="d" style={{ fontSize: 30 }}>{t.saveCode}</h1>
    <p className="m" style={{ lineHeight: 1.6 }}>{t.saveCodeText}</p>
    <div className="code">{account.recoveryCode}</div>
    <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
      <CopyButton text={account.recoveryCode} />
      <button className="btn" onClick={() => { account.codeSaved(); onDone() }}>{t.codeSaved}</button>
    </div>
  </div>
)

const SignedIn = ({ account, onLeave }) => (
  <>
    <div className="card">
      <h1 className="d" style={{ fontSize: 30 }}>{t.yourAccount}</h1>
      <p className="m" style={{ lineHeight: 1.6, overflowWrap: "anywhere" }}>{t.signedInAs(account.email)}</p>
      <button className="btn" style={{ alignSelf: "flex-start" }} onClick={() => onLeave("/sign-out")}>{t.signOut}</button>
    </div>
    {!account.google && <div className="card">
      <h2 className="d" style={{ fontSize: 22 }}>{t.changePassword}</h2>
      <Form
        fields={[{ ...known, label: t.currentPassword }, { ...chosen, name: "new_password", label: t.newPassword }]}
        submit={t.changePassword}
        done={t.passwordChanged}
        onSubmit={account.changePassword}
      />
    </div>}
    <details className="card">
      <summary style={{ cursor: "pointer", fontWeight: 600 }}>{t.deleteAccount}</summary>
      <p className="m" style={{ lineHeight: 1.6, margin: "12px 0" }}>{t.deleteAccountText}</p>
      <Form fields={account.google ? [] : [{ ...known, label: t.password }]} submit={t.deleteAccount} danger onSubmit={(form) => onLeave("/delete", form)} />
    </details>
  </>
)

export const Account = ({ account, googleSignIn, onDone, onLeave, onPrivacy }) => (
  <div className="feed">
    <div className="col" style={{ maxWidth: 480 }}>
      {account.email === undefined && <div className="sk" style={{ height: 320 }} />}
      {account.email === null && <SignedOut account={account} googleSignIn={googleSignIn} onDone={onDone} onPrivacy={onPrivacy} />}
      {account.email && account.recoveryCode && <RecoveryCode account={account} onDone={onDone} />}
      {account.email && !account.recoveryCode && <SignedIn account={account} onLeave={onLeave} />}
    </div>
  </div>
)
