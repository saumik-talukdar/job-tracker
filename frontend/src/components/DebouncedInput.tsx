import { useEffect, useState, type InputHTMLAttributes } from "react";

type Props = Omit<
  InputHTMLAttributes<HTMLInputElement>,
  "value" | "onChange"
> & {
  value: string;
  onCommit: (value: string) => void;
  delay?: number;
};

/** A text input that reports its value only after the user stops typing. */
export function DebouncedInput({
  value,
  onCommit,
  delay = 300,
  ...rest
}: Props) {
  const [text, setText] = useState(value);

  useEffect(() => {
    if (text === value) return;
    const id = window.setTimeout(() => onCommit(text), delay);
    return () => window.clearTimeout(id);
  }, [text, value, onCommit, delay]);

  return (
    <input
      {...rest}
      value={text}
      onChange={(event) => setText(event.target.value)}
    />
  );
}