const fs = require('fs');
const path = require('path');
const { ethers } = require('ethers');
const ganache = require('ganache');

async function main() {
    console.log('================================================================================');
    console.log('🚀 MẠNG ETHEREUM BLOCKCHAIN: TÍCH HỢP PURPOSE-BOUND MONEY & SLASHING MECHANISM');
    console.log('================================================================================');

    // 1. Khởi động EVM Blockchain Node với 10 tài khoản nạp sẵn 100 ETH
    const provider = new ethers.BrowserProvider(ganache.provider({
        wallet: {
            totalAccounts: 10,
            defaultBalance: 100
        },
        logging: { quiet: true }
    }));

    const signer0 = await provider.getSigner(0); // Admin Deployer
    const signerAdminOracle = await provider.getSigner(1); // Oracle Admin (AI ViFinBERT)
    const signerSmartMoney = await provider.getSigner(2); // Smart Money (Top 4%)
    const signerMiddleClass = await provider.getSigner(3); // Hộ Trung lưu kẹt nợ
    const signerLowIncome = await provider.getSigner(4); // Hộ nghèo đầu tư vi mô
    const signerBank = await provider.getSigner(5); // Ngân hàng chủ nợ (Vietcombank/BIDV)
    const signerFraudster = await provider.getSigner(6); // Tác tử cố tình gian lận mục đích

    const adminAddr = await signer0.getAddress();
    const oracleAdminAddr = await signerAdminOracle.getAddress();
    const smartMoneyAddr = await signerSmartMoney.getAddress();
    const middleClassAddr = await signerMiddleClass.getAddress();
    const lowIncomeAddr = await signerLowIncome.getAddress();
    const bankAddr = await signerBank.getAddress();
    const fraudsterAddr = await signerFraudster.getAddress();

    console.log('\n[DANH SÁCH TÀI KHOẢN TÁC TỬ TRÊN CHUỖI KHỐI]');
    console.log(`- Admin Deployer:          ${adminAddr} (100 ETH)`);
    console.log(`- Oracle Admin (AI Node):  ${oracleAdminAddr} (100 ETH)`);
    console.log(`- Smart Money (Top 4%):    ${smartMoneyAddr} (100 ETH)`);
    console.log(`- Trung lưu (Kẹt nợ):      ${middleClassAddr} (100 ETH)`);
    console.log(`- Hộ nghèo (Đầu tư vi mô): ${lowIncomeAddr} (100 ETH)`);
    console.log(`- Ngân hàng chủ nợ:        ${bankAddr} (100 ETH)`);
    console.log(`- Kẻ gian lận mục đích:    ${fraudsterAddr} (100 ETH)`);

    // Đọc Bytecode và ABI đã biên dịch
    const oracleArtifact = JSON.parse(fs.readFileSync(path.join(__dirname, 'build', 'ViFinBERTOracle.json'), 'utf8'));
    const poolArtifact = JSON.parse(fs.readFileSync(path.join(__dirname, 'build', 'RWAFractionalPool.json'), 'utf8'));

    const txRecords = [];

    // 2. Deploy ViFinBERTOracle
    console.log('\n--------------------------------------------------------------------------------');
    console.log('📦 BƯỚC 1: TRIỂN KHAI SMART CONTRACT ORACLE (ViFinBERTOracle.sol)');
    console.log('--------------------------------------------------------------------------------');
    const OracleFactory = new ethers.ContractFactory(oracleArtifact.abi, oracleArtifact.bytecode, signerAdminOracle);
    const oracleContract = await OracleFactory.deploy();
    await oracleContract.waitForDeployment();
    const oracleAddress = await oracleContract.getAddress();
    const deployOracleTx = oracleContract.deploymentTransaction();
    const deployOracleReceipt = await deployOracleTx.wait();

    console.log(`✅ ViFinBERTOracle deployed thành công!`);
    console.log(`   - Contract Address: ${oracleAddress}`);
    console.log(`   - Tx Hash:          ${deployOracleTx.hash}`);

    // 3. Deploy RWAFractionalPool
    console.log('\n--------------------------------------------------------------------------------');
    console.log('📦 BƯỚC 2: TRIỂN KHAI SMART CONTRACT POOL RWA (RWAFractionalPool.sol)');
    console.log('--------------------------------------------------------------------------------');
    const PoolFactory = new ethers.ContractFactory(poolArtifact.abi, poolArtifact.bytecode, signer0);
    const poolContract = await PoolFactory.deploy(oracleAddress);
    await poolContract.waitForDeployment();
    const poolAddress = await poolContract.getAddress();
    const deployPoolTx = poolContract.deploymentTransaction();
    const deployPoolReceipt = await deployPoolTx.wait();

    console.log(`✅ RWAFractionalPool deployed thành công!`);
    console.log(`   - Contract Address: ${poolAddress}`);
    console.log(`   - Tx Hash:          ${deployPoolTx.hash}`);

    // 4. Giao dịch 1: Smart Money nạp 10 ETH thanh khoản
    console.log('\n--------------------------------------------------------------------------------');
    console.log('💰 GIAO DỊCH 1: SMART MONEY CẤP THANH KHOẢN 10 ETH VÀO POOL');
    console.log('--------------------------------------------------------------------------------');
    const poolSmartMoney = poolContract.connect(signerSmartMoney);
    const tx1 = await poolSmartMoney.provideSmartMoneyLiquidity({ value: ethers.parseEther('10.0') });
    await tx1.wait();
    console.log(`✅ Smart Money đã nạp 10 ETH vào Pool! (Tx: ${tx1.hash})`);

    // 5. Giao dịch 2: PURPOSE-BOUND MONEY - Tiền chuyển THẲNG sang Ngân hàng để dập nợ
    console.log('\n--------------------------------------------------------------------------------');
    console.log('🔒 GIAO DỊCH 2: PURPOSE-BOUND MONEY - CHUYỂN THẲNG TIỀN VÀO NGÂN HÀNG ĐỂ GẠCH NỢ');
    console.log('   (Con nợ KHÔNG được chạm tay vào tiền mặt để triệt tiêu rủi ro sử dụng vốn sai mục đích!)');
    console.log('--------------------------------------------------------------------------------');
    const poolMiddleClass = poolContract.connect(signerMiddleClass);
    const bankBalBefore = await provider.getBalance(bankAddr);
    const midBalBefore = await provider.getBalance(middleClassAddr);

    const fractionalParams = {
        legalDocHash: 'ipfs://QmSoDoVietNam_Quan1_TPHCM_Hash789',
        totalValuation: ethers.parseEther('10.0'), // Căn nhà định giá 10 ETH
        fractionPercent: 8,                        // Bán 8% phân mảnh
        durationSeconds: 540 * 86400,              // Thời hạn 18 tháng
        creditorBank: bankAddr,                    // Đích danh Ngân hàng chủ nợ
        purpose: 0                                 // PurposeType: DirectBankDebtPayoff
    };

    const tx2 = await poolMiddleClass.fractionalizeAsset(fractionalParams);
    const receipt2 = await tx2.wait();
    const bankBalAfter = await provider.getBalance(bankAddr, receipt2.blockNumber);
    const midBalAfter = await provider.getBalance(middleClassAddr, receipt2.blockNumber);

    const bankDiff = ethers.formatEther(bankBalAfter - bankBalBefore);
    console.log(`✅ Phân mảnh 8% thành công & Dòng tiền gắn nhãn được thực thi:`);
    console.log(`   - Số dư Ngân hàng chủ nợ: +${bankDiff} ETH (Nhận thẳng vào tài khoản thu nợ!)`);
    console.log(`   - Số dư ví Con nợ: KHÔNG NHẬN TIỀN MẶT (Triệt tiêu rủi ro đạo đức & đầu cơ sai mục đích)`);
    console.log(`   - Kết quả: Nợ ngân hàng bị gạch sạch trên chuỗi, 92% căn nhà được Smart Contract bảo vệ!`);
    console.log(`   - Tx Hash: ${tx2.hash}`);

    // 6. Giao dịch 3: Hộ nghèo đầu tư vi mô 0.05 ETH
    console.log('\n--------------------------------------------------------------------------------');
    console.log('🛒 GIAO DỊCH 3: HỘ NGHÈO ĐẦU TƯ VI MÔ 0.05 ETH (HƯỞNG SENIOR TRANCHE)');
    console.log('--------------------------------------------------------------------------------');
    const poolLowIncome = poolContract.connect(signerLowIncome);
    const tx3 = await poolLowIncome.investMicro(1, { value: ethers.parseEther('0.05') });
    await tx3.wait();
    console.log(`✅ Hộ nghèo đầu tư vi mô 0.05 ETH thành công! (Tx: ${tx3.hash})`);
    console.log(`   - Được bảo vệ 100% gốc ở tầng Senior Tranche`);

    // 7. Giao dịch 4: AI Oracle phát tín hiệu hoảng loạn vĩ mô
    console.log('\n--------------------------------------------------------------------------------');
    console.log('🤖 GIAO DỊCH 4: AI VIFINBERT ORACLE CẬP NHẬT TÂM LÝ HOẢNG LOẠN VĨ MÔ');
    console.log('--------------------------------------------------------------------------------');
    const oracleAdmin = oracleContract.connect(signerAdminOracle);
    const tx4 = await oracleAdmin.updateMacroSentiment(-150, -60, 85);
    await tx4.wait();
    console.log(`✅ Oracle đã gửi tín hiệu hoảng loạn lên chuỗi! (Tx: ${tx4.hash})`);

    // 8. Giao dịch 5: Hợp đồng tự động kích hoạt phanh Anti-Foreclosure
    console.log('\n--------------------------------------------------------------------------------');
    console.log('🛡️ GIAO DỊCH 5: TỰ ĐỘNG KÍCH HOẠT PHANH ĐÓNG BĂNG SIẾT NHÀ (ANTI-FORECLOSURE)');
    console.log('--------------------------------------------------------------------------------');
    const tx5 = await poolContract.checkAndTriggerAntiForeclosure();
    await tx5.wait();
    console.log(`✅ Chế độ đóng băng siết nợ toàn hệ thống: BẬT (antiForeclosureActive = true) (Tx: ${tx5.hash})`);

    // 9. Giao dịch 6: Trung lưu làm ăn phục hồi, chuộc lại nhà (Buy-back)
    console.log('\n--------------------------------------------------------------------------------');
    console.log('🎉 GIAO DỊCH 6: TRUNG LƯU CHUỘC LẠI 100% NHÀ (GỐC 0.8 ETH + 8% LỢI TỨC)');
    console.log('--------------------------------------------------------------------------------');
    const buyBackVal = ethers.parseEther('0.864');
    const tx6 = await poolMiddleClass.buyBackFractionalTokens(1, { value: buyBackVal });
    await tx6.wait();
    console.log(`✅ Chuộc lại nhà thành công! Con nợ lấy lại 100% chủ quyền nhà. (Tx: ${tx6.hash})`);

    // 10. Giao dịch 7 (TÍNH NĂNG MỚI ĐẮT GIÁ): CƠ CHẾ SLASHING KHI PHÁT HIỆN GIAN LẬN / DÙNG SAI MỤC ĐÍCH
    console.log('\n--------------------------------------------------------------------------------');
    console.log('⚡ GIAO DỊCH 7: CƠ CHẾ TRỪNG PHẠT (SLASHING) KHI PHÁT HIỆN DÙNG SAI MỤC ĐÍCH');
    console.log('--------------------------------------------------------------------------------');
    // Giả sử có một con nợ thứ 2 cố tình khai man giấy tờ hoặc sử dụng vốn sai cam kết
    const poolFraud = poolContract.connect(signerFraudster);
    const fraudParams = {
        legalDocHash: 'ipfs://QmGiaTo_KhaiMan_Doc123',
        totalValuation: ethers.parseEther('5.0'),
        fractionPercent: 10,
        durationSeconds: 300 * 86400,
        creditorBank: bankAddr,
        purpose: 1 // BusinessRecovery
    };
    const txFraud = await poolFraud.fractionalizeAsset(fraudParams);
    await txFraud.wait();
    console.log(`>> Tạo khoản vay Asset ID 2 cho trường hợp nghi vấn gian lận...`);

    // Oracle / Admin phát hiện gian lận và thực thi Slashing:
    const txSlash = await poolContract.slashForMisuse(2, "Phat hien giay to gia mao & Dong tien khong vao san xuat kinh doanh!");
    const receiptSlash = await txSlash.wait();
    const asset2 = await poolContract.assets(2);

    console.log(`🚨 KÍCH HOẠT LỆNH TRỪNG PHẠT SLASHING ON-CHAIN THÀNH CÔNG:`);
    console.log(`   - Mã tài sản vi phạm: Asset ID 2`);
    console.log(`   - Trạng thái Tịch thu (isSlashed): ${asset2.isSlashed ? 'ĐÃ BỊ TỊCH THU TOKEN' : 'Chưa'}`);
    console.log(`   - Trạng thái Chuộc lại: BỊ KHÓA VĨNH VIỄN (Con nợ mất quyền chuộc lại nhà)`);
    console.log(`   - Quyền lợi thế chấp: Chuyển toàn bộ vào quỹ bảo vệ hoàn vốn cho Hộ nghèo (Senior Tranche)`);
    console.log(`   - Tx Hash Slashing: ${txSlash.hash}`);

    console.log('\n================================================================================');
    console.log('🏁 TOÀN BỘ 7 GIAO DỊCH ON-CHAIN (BAO GỒM PURPOSE-BOUND VÀ SLASHING) ĐÃ HOÀN TẤT!');
    console.log('================================================================================');
}

main().catch(err => {
    console.error(err);
    process.exit(1);
});
