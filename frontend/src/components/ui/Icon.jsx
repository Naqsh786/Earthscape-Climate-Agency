/* src/components/ui/Icon.jsx — Reusable SVG icon component backed by public/icons.svg symbols
 *
 * Usage:
 *   <Icon name="react-icon" size={24} aria-label="React" />
 *   <Icon name="github-icon" size={20} className="text-current" />
 *
 * All icons render in currentColor by default so they inherit text color.
 * Size defaults to 24px; pass a number or CSS string (e.g. "1.5rem").
 */

import { useCallback } from "react";

const ICON_SIZE = 24;

export function Icon({ name, size = ICON_SIZE, className = "", ariaLabel, ...rest }) {
  const href = useCallback(() => `#${name}`, [name]);

  return (
    <svg
      role="img"
      aria-label={ariaLabel}
      aria-hidden={ariaLabel ? undefined : true}
      width={typeof size === "number" ? size : undefined}
      height={typeof size === "number" ? size : undefined}
      style={{
        width: typeof size === "string" ? size : undefined,
        height: typeof size === "string" ? size : undefined,
        display: "inline-block",
        verticalAlign: "middle",
      }}
      className={className}
      {...rest}
    >
      <use href={href()} />
    </svg>
  );
}
