export function ZodiacWheel() {
  const signs = ['♈','♉','♊','♋','♌','♍','♎','♏','♐','♑','♒','♓'];
  const radius = 260;
  const glyphRadius = 235;
  const innerRadius = 190;
  const cx = 300;
  const cy = 300;

  const segments = signs.map((sign, i) => {
    const startAngle = (i * 30 - 90) * (Math.PI / 180);
    const endAngle = ((i + 1) * 30 - 90) * (Math.PI / 180);
    const midAngle = ((i + 0.5) * 30 - 90) * (Math.PI / 180);

    const x1 = cx + radius * Math.cos(startAngle);
    const y1 = cy + radius * Math.sin(startAngle);
    const x2 = cx + radius * Math.cos(endAngle);
    const y2 = cy + radius * Math.sin(endAngle);

    const ix1 = cx + innerRadius * Math.cos(startAngle);
    const iy1 = cy + innerRadius * Math.sin(startAngle);

    const gx = cx + glyphRadius * Math.cos(midAngle);
    const gy = cy + glyphRadius * Math.sin(midAngle);

    const strokeColor = i % 2 === 0 ? '#c9a84c' : '#9b8ec4';

    return (
      <g key={i}>
        {/* Segment arc */}
        <path
          d={`M ${ix1} ${iy1} L ${x1} ${y1} A ${radius} ${radius} 0 0 1 ${x2} ${y2} L ${cx + innerRadius * Math.cos(endAngle)} ${cy + innerRadius * Math.sin(endAngle)} A ${innerRadius} ${innerRadius} 0 0 0 ${ix1} ${iy1}`}
          fill="none"
          stroke={strokeColor}
          strokeWidth="0.5"
          opacity="0.3"
        />
        {/* Spoke line */}
        <line
          x1={ix1}
          y1={iy1}
          x2={x1}
          y2={y1}
          stroke={strokeColor}
          strokeWidth="0.5"
          opacity="0.2"
        />
        {/* Zodiac glyph */}
        <text
          x={gx}
          y={gy}
          textAnchor="middle"
          dominantBaseline="central"
          fill={strokeColor}
          fontSize="18"
          fontFamily="serif"
          opacity="0.5"
        >
          {sign}
        </text>
      </g>
    );
  });

  return (
    <div
      className="absolute inset-0 flex items-center justify-center pointer-events-none select-none"
      aria-hidden="true"
    >
      <svg
        viewBox="0 0 600 600"
        width="600"
        height="600"
        className="animate-zodiac-spin"
        style={{ opacity: 0.12 }}
      >
        {/* Outer ring */}
        <circle
          cx={cx}
          cy={cy}
          r={radius}
          fill="none"
          stroke="#c9a84c"
          strokeWidth="0.5"
          opacity="0.4"
        />
        {/* Inner ring */}
        <circle
          cx={cx}
          cy={cy}
          r={innerRadius}
          fill="none"
          stroke="#9b8ec4"
          strokeWidth="0.5"
          opacity="0.3"
        />
        {segments}
      </svg>
    </div>
  );
}
