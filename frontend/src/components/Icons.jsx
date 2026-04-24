import { cn } from "../lib/utils";

function SvgIcon({ children, className }) {
  return (
    <svg
      aria-hidden="true"
      className={cn("h-4 w-4 shrink-0", className)}
      fill="none"
      viewBox="0 0 24 24"
    >
      {children}
    </svg>
  );
}

export function AlertTriangleIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M12 9v4m0 4h.01M10.3 4.7 2.7 18a1.5 1.5 0 0 0 1.3 2.25h16a1.5 1.5 0 0 0 1.3-2.25L13.7 4.7a1.5 1.5 0 0 0-2.6 0Z"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function ArrowLeftIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M19 12H5m6-6-6 6 6 6"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function CheckIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="m5 12 4 4L19 6"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function CopyIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M8 8V5.8A1.8 1.8 0 0 1 9.8 4h8.4A1.8 1.8 0 0 1 20 5.8v8.4a1.8 1.8 0 0 1-1.8 1.8H16M5.8 8h8.4A1.8 1.8 0 0 1 16 9.8v8.4a1.8 1.8 0 0 1-1.8 1.8H5.8A1.8 1.8 0 0 1 4 18.2V9.8A1.8 1.8 0 0 1 5.8 8Z"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function DownloadIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M12 4v10m0 0 4-4m-4 4-4-4M5 20h14"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function EditIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="m4 16.8-.7 3.9 3.9-.7L18.4 8.8a2.1 2.1 0 0 0-3-3L4 16.8Zm10-9 2.2 2.2"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function BuildingIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M4 20V7.5A1.5 1.5 0 0 1 5.5 6H10v14H4Zm10 0V4.5A1.5 1.5 0 0 1 15.5 3h3A1.5 1.5 0 0 1 20 4.5V20h-6ZM7 9.5h1M7 13h1m9-5.5h1M17 11h1M7 16.5h1M17 14.5h1"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function CalendarIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M7 4v3M17 4v3M5 9h14M6.5 6h11A1.5 1.5 0 0 1 19 7.5v10A1.5 1.5 0 0 1 17.5 19h-11A1.5 1.5 0 0 1 5 17.5v-10A1.5 1.5 0 0 1 6.5 6Z"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function ExternalLinkIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M14 4h6v6M20 4l-9 9M11 6H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-5"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function EyeIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6Z"
        stroke="currentColor"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
      <path
        d="M12 14.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Z"
        stroke="currentColor"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function FileTextIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M7 4h7l3 3v13H7V4Zm7 0v4h3M9.5 12h5M9.5 16h5"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function GaugeIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M5 19V5h14v14H5Zm4-4V9m3 6v-4m3 4V8"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function HomeIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M4 20V8l8-4 8 4v12M9 20v-7h6v7"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function LogOutIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M10 6H6v12h4M14 8l4 4-4 4M18 12H9"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function MenuIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M4 7h16M4 12h16M4 17h16"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function LayoutGridIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M4 5.5A1.5 1.5 0 0 1 5.5 4h5A1.5 1.5 0 0 1 12 5.5v5A1.5 1.5 0 0 1 10.5 12h-5A1.5 1.5 0 0 1 4 10.5v-5ZM12 5.5A1.5 1.5 0 0 1 13.5 4h5A1.5 1.5 0 0 1 20 5.5v5a1.5 1.5 0 0 1-1.5 1.5h-5a1.5 1.5 0 0 1-1.5-1.5v-5ZM4 13.5A1.5 1.5 0 0 1 5.5 12h5a1.5 1.5 0 0 1 1.5 1.5v5a1.5 1.5 0 0 1-1.5 1.5h-5A1.5 1.5 0 0 1 4 18.5v-5ZM12 16h8"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function PlusIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path d="M12 5v14M5 12h14" stroke="currentColor" strokeLinecap="round" strokeWidth="1.8" />
    </SvgIcon>
  );
}

export function QrCodeIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M4 4h6v6H4V4Zm10 0h6v6h-6V4ZM4 14h6v6H4v-6Zm10 0h2m4 0h-2m-4 4h6m-2-4v6"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function ReceiptIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M7 3h10v18l-2-1.2L13 21l-2-1.2L9 21l-2-1.2V3Zm3 6h4M10 13h4M10 17h2"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function RefreshIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M20 7v5h-5M4 17v-5h5M18.1 9A7 7 0 0 0 6.3 7.1L4 12m16 0-2.3 4.9A7 7 0 0 1 5.9 15"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function SearchIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="m20 20-4.2-4.2M11 17a6 6 0 1 0 0-12 6 6 0 0 0 0 12Z"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function SparkIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M13 3 5 14h6l-1 7 8-11h-6l1-7Z"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function TrashIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M5 7h14M10 11v5m4-5v5M8 7l1-3h6l1 3m1 0-.7 12H7.7L7 7"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function WrenchIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path
        d="M14.5 6.5a4.5 4.5 0 0 0 5.1 5.1l-7.8 7.8a2.8 2.8 0 0 1-4 0l-3.2-3.2a2.8 2.8 0 0 1 0-4l7.8-7.8a4.5 4.5 0 0 0 2.1 2.1ZM7.5 14.5l2 2"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </SvgIcon>
  );
}

export function XIcon({ className }) {
  return (
    <SvgIcon className={className}>
      <path d="m6 6 12 12M18 6 6 18" stroke="currentColor" strokeLinecap="round" strokeWidth="1.8" />
    </SvgIcon>
  );
}
