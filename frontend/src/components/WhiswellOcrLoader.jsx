import WhiswellLogo, { useBrandTheme } from './WhiswellLogo';

export default function WhiswellOcrLoader({
  message = 'Whiswell descifrează scrisoarea și pregătește dorințele...',
}) {
  const { ocrSubtitle } = useBrandTheme();

  return (
    <div className="whiswell-ocr-loader" role="status" aria-live="polite">
      <div className="whiswell-ocr-loader__emblem-wrap">
        <span className="whiswell-ocr-loader__halo" />
        <WhiswellLogo size={104} showText={false} animated={true} />
      </div>
      <p className="whiswell-ocr-loader__title">{message}</p>
      <p className="whiswell-ocr-loader__subtitle">{ocrSubtitle}</p>
      <div className="whiswell-ocr-loader__bar">
        <span className="whiswell-ocr-loader__bar-fill" />
      </div>
    </div>
  );
}