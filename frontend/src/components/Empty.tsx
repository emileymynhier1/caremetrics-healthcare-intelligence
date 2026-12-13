import { Database } from "lucide-react";
export function Empty({ title, text }: { title: string; text: string }) {
  return (
    <div className="empty">
      <Database size={26} />
      <h3>{title}</h3>
      <p>{text}</p>
    </div>
  );
}
