import type { CSSProperties } from 'react';
import { featured } from './seed';
const range = (n: number) => Array.from({ length: n }, (_, i) => i);
export const colors = ['#3469b4', '#8054ad', '#258065', '#c16c2a', '#147e94', '#576475'];
const shades = ['#e7f1ff', '#f2ebff', '#e1f4eb', '#fff0de', '#def3f7', '#edf1f5'];
export function tint(id: string): CSSProperties {
  let i = featured.indexOf(id);
  if (i < 0) i = 5;
  return { '--ink': colors[i], '--tint': shades[i] } as CSSProperties;
}
export function Brand() {
  return (
    <svg
      viewBox="32 108 454 300"
      width="48"
      height="34"
      fill="none"
      stroke="currentColor"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path
        d="M146 134 C91 134 54 177 54 239 C54 301 91 344 146 344 C199 344 236 301 236 239 C236 177 199 134 146 134Z M272 346V146L368 251L464 146V346"
        strokeWidth="33"
      />
      <path d="M106 358 C154 348 202 356 256 386 C310 356 358 348 406 358" strokeWidth="21" />
      <path d="M256 386 C228 332 190 293 147 267" stroke="#38a589" strokeWidth="18" />
    </svg>
  );
}
function Bridge() {
  const front = [
      [35, 78],
      [71, 43],
      [109, 34],
      [147, 25],
      [181, 45],
      [216, 65],
    ],
    back = front.map(([x, y]) => [x - 20, y - 12]);
  function truss(pts: number[][], opacity: number) {
    const foot = (i: number) => [pts[i][0], pts[0][1] - i * 2.6];
    const path =
      'M' +
      pts.join(' ') +
      'L' +
      foot(0) +
      [1, 2, 3, 4]
        .map((i) => ' M' + pts[i] + 'L' + foot(i) + ' ' + pts[i === 1 || i === 2 ? i + 1 : i - 1])
        .join('') +
      'M' +
      foot(2) +
      'L' +
      pts[3] +
      ' ' +
      foot(4);
    return (
      <g opacity={opacity}>
        <path d={path} strokeWidth="3.6" />
        <path d={path} strokeWidth="1.25" stroke="var(--tint)" />
        {[...pts, ...range(4).map((i) => foot(i + 1))].map(([x, y], i) => (
          <circle cx={x} cy={y} r="2" key={i} fill="white" strokeWidth="1.3" />
        ))}
      </g>
    );
  }
  return (
    <g transform="translate(9 4)" strokeLinejoin="round">
      <g strokeWidth=".7" opacity=".58">
        <path d="M9 85L234 69 M15 55V88 M35 65V100 M216 50V87 M35 94L216 81 M31 98L39 90 M212 85L220 77 M6 66L6 31 M2 66H16 M2 31H65 M3 34L9 28 M3 69L9 63" />
        <path
          strokeDasharray="4 3"
          d="M-20 45L247 -18 M56 8V100 M89 6V100 M127 -10V99 M181 12V89 M-5 69L260 48"
        />
      </g>
      {truss(back, 0.68)}
      <path d="M15 66L196 53L216 65L216 70L35 83L15 71Z" fill="#accaf3" />
      <path d="M15 66L196 53L216 65L35 78Z" fill="#cfe2fa" />
      {range(21).map((i) => (
        <path
          key={i}
          d={'M' + (15 + i * 9.04) + ' ' + (66 - i * 0.65) + 'l20 12'}
          strokeWidth=".62"
        />
      ))}
      {front.map((p, i) => (
        <path
          key={i}
          d={'M' + p + 'L' + back[i] + (i < 5 ? ' ' + front[i + 1] : '')}
          strokeWidth="1.2"
        />
      ))}
      {range(3).map((i) => (
        <path key={i} d={'M' + front[i + 1] + 'L' + back[i + 2]} strokeWidth=".95" />
      ))}
      {truss(front, 1)}
      <path d="M29 89l6-8 6 7Z M209 76l7-9 6 8Z" fill="white" />
      <path d="M23 90l24-2 M205 77l21-2" strokeWidth="1.5" />
    </g>
  );
}
function Script() {
  const lines = [
    'M0 5q5-9 6-4t-4 4q12-8 9-12t-5 7q-2 12 10-1q-3 10 5 0t-2 4q6-10 7-5t8 3l5-3q-12 13-6 10t11-12q-3 10 5 3l5-2q3 0-5 6q4 1 11-6t-2 5q2 3 12-4q-5 10 5 1l4-3q-6 12 7-1q-5 10 6 3l12-3',
    'M0 2q-4-10 5-9t-6 13q7-3 11-13t-2-2q-4 17 4 11t3 3q8-11 8-5t4 2t5-3q-7 11 7 0l6-3q-14 17-6 11l13-14q-10 14 2 6q-4 9 10 0t4 3q-5 9-5 2q16-10 22-4q-7 7 9 1l6-2',
  ];
  return (
    <g transform="translate(6 0)">
      <g transform="translate(22 25) rotate(-6)" strokeWidth="1.1">
        <path d="M7 3H134V75H7Q0 77 3 69L8 14Z" fill="#dfcefa" opacity=".8" />
        <path
          d="M7 0H142Q145 5 142 12L138 67Q137 72 133 72H0Q5 68 4 61L8 8Q6 1 1 2Z"
          fill="#fcf9ff"
        />
        <path
          d="M-1 6Q1-2 6 4Q9 8 7 10H-4Z M124 65H-5Q-4 73 4 72H133Q126 72 124 65Z"
          fill="#d9c2f4"
        />
        {range(4).map((i) => (
          <path
            key={i}
            d={lines[i % 2]}
            transform={
              'translate(' +
              (i % 2 ? 17 : 19) +
              ' ' +
              (14 + i * 14) +
              ') scale(' +
              (i === 3 ? 0.79 : 1) +
              ' 1)'
            }
            strokeWidth="1.38"
            opacity=".85"
          />
        ))}
      </g>
      <g transform="translate(117 91) rotate(-48) scale(1.17 1)">
        <path
          d="M10 0Q35-22 60-16L55-12L67-15Q86-15 104-3 Q94 8 68 12L73 7L63 13Q48 16 31 10L37 7L26 9Z"
          fill="#d5b9ef"
          strokeWidth="1.25"
        />
        <path d="M12 0Q66-6 104-3Q79-17 63-15L55-12L60-16Q33-20 12 0" fill="#f3e7ff" />
        <path d="M-4 2Q48-8 103-3" strokeWidth="1.9" />
        {range(16).map((i) => (
          <path
            key={i}
            d={
              'M' +
              (17 + i * 4.85) +
              ' ' +
              (-1 - Math.sin(i * 0.165) * 3.2) +
              ' q3 -4 10 -' +
              (5 + Math.sin(i * 0.2) * 6) +
              'm-10 ' +
              (6 + Math.sin(i * 0.2) * 6) +
              'q6 5 13 ' +
              (6 + Math.sin(i * 0.25) * 7)
            }
            strokeWidth=".8"
            opacity=".85"
          />
        ))}
      </g>
    </g>
  );
}
function Photo() {
  return (
    <g strokeWidth="1.35">
      <rect x="51" y="12" width="148" height="84" rx="1" fill="#f5fffa" />
      <circle cx="160" cy="35" r="13" fill="#b9e8d1" stroke="none" />
      <path
        fill="#d1efdf"
        d="M51 74L72 51L85 59L110 28L130 54L139 43L167 67L183 55L199 69V96H51Z"
      />
      <path
        fill="#84c8a9"
        strokeWidth="1"
        d="M51 82L78 62L90 67L110 29L105 52L114 45L135 75L143 60L166 75L187 64L199 79V96H51Z"
      />
      <path d="M51 82L110 28L130 54L139 43L168 68L182 55L199 69 M85 59L72 51L51 74" fill="none" />
      <path d="M51 88Q77 75 98 77T150 83L199 70V96H51Z" fill="#57ab89" />
      {range(28).map((i) => {
        let h = Math.sin(i * 12) * 5 + 12 + Math.cos(i * 0.23) * 7;
        return (
          <path
            key={i}
            transform={'translate(' + (55 + i * 5.2) + ' 95) scale(' + h / 20 + ')'}
            d="M0 -22L-4 -12H-2L-6 -5H-3L-7 0H7L3-5H6L2-12H4Z"
            fill="currentColor"
            stroke="none"
          />
        );
      })}
      <path d="M51 12V96H199V12H51 M75 40H93M65 32H83M151 51H180" opacity=".85" />
      <path d="M43 22V5H61M189 5H207V22M207 86V103H189M61 103H43V86" strokeWidth="2.7" />
      <path d="M100 12V96 M150 12V96 M51 40H199 M51 68H199" strokeDasharray="3 3" opacity=".32" />
    </g>
  );
}
function Nib() {
  return (
    <g>
      <path d="M16 87C52 87 36 21 93 23S138 90 181 82Q207 78 230 27" strokeWidth="2.4" />
      <path d="M35 21L153 25M128 91L222 75" strokeWidth="1.1" />
      {[
        [35, 21],
        [153, 25],
        [128, 91],
        [222, 75],
      ].map(([x, y], i) => (
        <circle key={i} cx={x} cy={y} r="3.6" fill="currentColor" />
      ))}
      {[
        [16, 87],
        [93, 23],
        [181, 82],
        [230, 27],
      ].map(([x, y], i) => (
        <rect key={i} x={x - 4} y={y - 4} width="8" height="8" strokeWidth="1.9" fill="#fffdf8" />
      ))}
      <g
        transform="translate(126 54) rotate(45) scale(.67)"
        strokeWidth="1.8"
        strokeLinejoin="round"
      >
        <path d="M0 0L42 -19L58 -14V14L42 19Z" fill="#fffbf3" />
        <path d="M0 0L42 19L58 14V0Z" fill="#fed8a9" />
        <path d="M0 0H27" strokeWidth="2.5" />
        <circle cx="29" r="5.5" fill="#fff9ee" />
        <rect x="55" y="-19" width="9" height="38" rx="2" fill="#edb471" />
        <path d="M64-15H83V15H64Z" fill="#fff7ed" />
        <path d="M64 5H83V15H64Z" fill="#f4c38b" />
      </g>
    </g>
  );
}
function Surface() {
  const point = (u: number, v: number) => {
    const z = 24 * Math.sin(u * 3.5 - 0.55) * Math.cos(v * 2) + 7 * Math.cos(u * 2 + v * 3);
    return [(125 + (u - v) * 52).toFixed(2), (57 + (u + v) * 18 - z).toFixed(2)].join(',');
  };
  const a = range(31).map((i) => i / 15 - 1);
  return (
    <g>
      <path
        d="M125 4V99 M18 83L225 19 M20 15L232 88 M34 70L106 98M164 95L213 81"
        opacity=".52"
        strokeDasharray="4 3"
      />
      {a.map((v, j) => (
        <path
          key={j}
          strokeWidth=".92"
          d={
            'M' +
            a.map((u) => point(u, v)).join(' ') +
            (j
              ? 'L' +
                a
                  .map((u) => point(u, a[j - 1]))
                  .reverse()
                  .join(' ') +
                'Z'
              : '')
          }
          fill={j ? (j < 15 ? '#bce3ed' : '#d9f4f8') : 'none'}
        />
      ))}
      {a.map((u, j) => (
        <path key={j} strokeWidth=".78" d={'M' + a.map((v) => point(u, v)).join(' ')} />
      ))}
    </g>
  );
}
const pict = [Bridge, Script, Photo, Nib, Surface];
export function Art({ id }: { id: string }) {
  const Picture = pict[featured.indexOf(id)];
  return (
    <div className="art" aria-hidden="true">
      <svg
        viewBox="0 0 250 110"
        fill="none"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <Picture />
      </svg>
    </div>
  );
}
