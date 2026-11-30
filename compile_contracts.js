const fs = require('fs');
const path = require('path');
const solc = require('solc');

const oracleSource = fs.readFileSync(path.join(__dirname, 'contracts', 'ViFinBERTOracle.sol'), 'utf8');
const poolSource = fs.readFileSync(path.join(__dirname, 'contracts', 'RWAFractionalPool.sol'), 'utf8');

const input = {
    language: 'Solidity',
    sources: {
        'ViFinBERTOracle.sol': { content: oracleSource },
        'RWAFractionalPool.sol': { content: poolSource }
    },
    settings: {
        optimizer: {
            enabled: true,
            runs: 200
        },
        viaIR: true,
        outputSelection: {
            '*': {
                '*': ['abi', 'evm.bytecode']
            }
        }
    }
};

console.log('>> Compiling contracts with solc 0.8.20...');
const output = JSON.parse(solc.compile(JSON.stringify(input)));

if (output.errors) {
    let hasError = false;
    for (const error of output.errors) {
        console.log(error.formattedMessage);
        if (error.severity === 'error') hasError = true;
    }
    if (hasError) process.exit(1);
}

if (!fs.existsSync(path.join(__dirname, 'build'))) {
    fs.mkdirSync(path.join(__dirname, 'build'));
}

const oracleData = output.contracts['ViFinBERTOracle.sol']['ViFinBERTOracle'];
const poolData = output.contracts['RWAFractionalPool.sol']['RWAFractionalPool'];

fs.writeFileSync(path.join(__dirname, 'build', 'ViFinBERTOracle.json'), JSON.stringify({
    contractName: 'ViFinBERTOracle',
    abi: oracleData.abi,
    bytecode: oracleData.evm.bytecode.object
}, null, 2));

fs.writeFileSync(path.join(__dirname, 'build', 'RWAFractionalPool.json'), JSON.stringify({
    contractName: 'RWAFractionalPool',
    abi: poolData.abi,
    bytecode: poolData.evm.bytecode.object
}, null, 2));

console.log('>> Successfully compiled both contracts! Saved to build/ViFinBERTOracle.json and build/RWAFractionalPool.json');
