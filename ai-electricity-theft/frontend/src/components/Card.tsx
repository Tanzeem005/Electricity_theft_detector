import React from "react";

interface CardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  variant?: "default" | "success" | "warning" | "danger";
  icon?: React.ReactNode;
}

const Card: React.FC<CardProps> = ({
  title,
  value,
  subtitle,
  variant = "default",
  icon,
}) => {
  const variantClasses = {
    default: "bg-white border-l-4 border-blue-500",
    success: "bg-green-50 border-l-4 border-green-500",
    warning: "bg-yellow-50 border-l-4 border-yellow-500",
    danger: "bg-red-50 border-l-4 border-red-500",
  };

  return (
    <div className={`p-6 rounded-lg shadow ${variantClasses[variant]}`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-gray-600">{title}</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{value}</p>
          {subtitle && <p className="text-xs text-gray-500 mt-1">{subtitle}</p>}
        </div>
        {icon && <div className="text-2xl">{icon}</div>}
      </div>
    </div>
  );
};

export default Card;
