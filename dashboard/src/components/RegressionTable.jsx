import regression from '../data/regression_results.json';

/**
 * Regressionstabeller for ITS og DiD. Viser koefficient, std. fejl,
 * t-statistik, p-værdi og signifikansstjerner — alt læst direkte fra
 * JSON-output fra Python-pipelinen.
 */

function formatCoef(n) {
  if (n === null || n === undefined) return '–';
  return n.toLocaleString('da-DK', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 3,
  });
}

function formatPValue(p) {
  if (p === null || p === undefined) return '–';
  if (p < 0.001) return '< 0,001';
  return p.toLocaleString('da-DK', {
    minimumFractionDigits: 3,
    maximumFractionDigits: 3,
  });
}

function RegressionBlock({ title, description, data, keyInsight }) {
  return (
    <div className="regression-block">
      <div className="regression-header">
        <h3>{title}</h3>
        <p>{description}</p>
      </div>
      <div className="table-wrapper">
        <table className="regression-table">
          <thead>
            <tr>
              <th>Parameter</th>
              <th className="num">Koef.</th>
              <th className="num">Std. fejl</th>
              <th className="num">t</th>
              <th className="num">p-værdi</th>
              <th>Sig.</th>
            </tr>
          </thead>
          <tbody>
            {data.parameters.map((p) => {
              const isKey = p.name === keyInsight;
              return (
                <tr key={p.name} className={isKey ? 'is-key' : ''}>
                  <td>{p.label}</td>
                  <td className="num mono">{formatCoef(p.coef)}</td>
                  <td className="num mono">{formatCoef(p.se)}</td>
                  <td className="num mono">{formatCoef(p.t)}</td>
                  <td className="num mono">{formatPValue(p.p)}</td>
                  <td className="mono">{p.significance}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <div className="regression-footer">
        <span>
          <strong>N</strong> = {data.n_obs}
        </span>
        <span>
          <strong>R²</strong> ={' '}
          {data.r_squared.toLocaleString('da-DK', {
            minimumFractionDigits: 3,
            maximumFractionDigits: 3,
          })}
        </span>
        <span>
          <strong>Adj. R²</strong> ={' '}
          {data.adj_r_squared.toLocaleString('da-DK', {
            minimumFractionDigits: 3,
            maximumFractionDigits: 3,
          })}
        </span>
      </div>
    </div>
  );
}

export default function RegressionTable() {
  return (
    <div className="regression-grid">
      <RegressionBlock
        title="ITS-model — behandlingsgruppen"
        description="Interrupted Time Series. Modellen tillader et niveauspring og en trendændring ved reformen. Afhængig variabel: antal personer i behandlingsgruppen pr. måned."
        data={regression.its}
        keyInsight="post_reform"
      />
      <RegressionBlock
        title="DiD-model — indekserede data"
        description="Difference-in-differences. Kontrolgruppen er EU/EØS-lønarbejde og selvstændige. Begge grupper er indekseret med marts 2023 = 100. Afhængig variabel: indeksværdi."
        data={regression.did}
        keyInsight="did"
      />
    </div>
  );
}
