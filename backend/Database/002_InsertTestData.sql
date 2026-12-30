DO $$
BEGIN
FOR counter IN 1..120 LOOP
  INSERT INTO "tblOrders"(item, quantity, provider)
  VALUES (CONCAT('itemNo', counter), (RANDOM() + 0.1 )*100, CASE WHEN RANDOM() > 0.5 THEN 'aws' ELSE 'gcp' END);
END LOOP;
END $$;